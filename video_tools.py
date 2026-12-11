"""Video tools: explicit authorization, no credentials, no shell, no overwrite."""
import json, math, os, re, shutil, subprocess, time, uuid
from pathlib import Path
from urllib.parse import urlsplit, parse_qs
from extra_modules import binary


def output_folder(parent, prefix):
    root = Path(parent).expanduser().resolve()
    root.mkdir(parents=True, exist_ok=True)
    out = root / (prefix + '_' + time.strftime('%Y%m%d_%H%M%S') + '_' + uuid.uuid4().hex[:6])
    out.mkdir()
    return out


def youtube_id(url):
    parsed = urlsplit(url.strip())
    if parsed.scheme != 'https' or parsed.username or parsed.password or parsed.port not in (None, 443):
        raise ValueError('Chỉ nhận URL YouTube HTTPS hợp lệ.')
    host = (parsed.hostname or '').lower()
    path = parsed.path.strip('/').split('/')
    if host == 'youtu.be' and len(path) == 1:
        value = path[0]
    elif host in ('youtube.com', 'www.youtube.com', 'm.youtube.com') and path == ['watch']:
        value = parse_qs(parsed.query).get('v', [''])[0]
    elif host in ('youtube.com', 'www.youtube.com', 'm.youtube.com') and len(path) == 2 and path[0] in ('shorts', 'live'):
        value = path[1]
    else:
        raise ValueError('Hãy nhập link một video YouTube, không phải playlist hoặc kênh.')
    if not re.fullmatch(r'[A-Za-z0-9_-]{11}', value):
        raise ValueError('Mã video YouTube không hợp lệ.')
    return value


def run_process(args, notify, cancel, cwd=None):
    # Never use a shell; never expose credentials or URL query tokens in log.
    import tempfile
    with tempfile.TemporaryFile() as err:
        p = subprocess.Popen(args, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=err, cwd=cwd,
                             creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
        try:
            while p.poll() is None:
                if cancel.is_set():
                    p.terminate()
                    try: p.wait(timeout=5)
                    except subprocess.TimeoutExpired: p.kill(); p.wait()
                    raise RuntimeError('Đã hủy tác vụ; có thể còn file chưa hoàn chỉnh.')
                time.sleep(.15)
            if p.returncode:
                err.seek(0, 2); size = err.tell(); err.seek(max(0, size-2500)); message = err.read().decode('utf-8', 'replace')
                raise RuntimeError('Công cụ video báo lỗi (mã %s): %s' % (p.returncode, message.strip()))
        finally:
            if p.poll() is None: p.kill(); p.wait()


def download_youtube(url, parent, quality, executable, authorized, notify, cancel):
    if not authorized: raise ValueError('Chỉ tải video khi có quyền và nền tảng cho phép tải.')
    vid = youtube_id(url)
    if quality not in (360, 480, 720, 1080): raise ValueError('Chất lượng không hợp lệ.')
    # External trusted installation; no automatic installation, cookies, login or access bypass.
    ytdlp = binary('yt-dlp', executable)
    ff = binary('ffmpeg')
    out = output_folder(parent, 'youtube')
    notify('Đang tải một video được cấp quyền; không tải playlist...', None)
    fmt = 'bv*[height<=%d][ext=mp4]+ba[ext=m4a]/b[height<=%d][ext=mp4]' % (quality, quality)
    run_process([ytdlp, '--ignore-config', '--no-playlist', '--no-overwrites', '--no-progress', '--no-warnings',
                 '--no-cookies', '--no-cookies-from-browser', '--no-netrc', '--no-mtime',
                 '--ffmpeg-location', str(Path(ff).parent), '-f', fmt, '--merge-output-format', 'mp4',
                 '-o', str(out/'%(title).120B_%(id)s.%(ext)s'), '--', 'https://www.youtube.com/watch?v='+vid], notify, cancel, cwd=str(out))
    files = list(out.glob('*.mp4'))
    if not files: raise RuntimeError('Không tìm thấy MP4 hoàn chỉnh. Kiểm tra quyền tải và định dạng video.')
    notify('Đã tải %d video' % len(files), 100)
    return out


def probe_duration(path, executable=''):
    f = binary('ffprobe', executable)
    r = subprocess.run([f, '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=codec_type:format=duration', '-of', 'json', str(Path(path).resolve())], capture_output=True, timeout=30, check=True)
    data = json.loads(r.stdout.decode('utf-8'))
    if not data.get('streams'): raise ValueError('File không có luồng video.')
    duration = float(data['format']['duration'])
    if not math.isfinite(duration) or duration <= 0: raise ValueError('Không đọc được thời lượng video.')
    return duration


def plan_segments(duration, seconds, overlap=0, start=0, end=None):
    end = duration if end is None else min(float(end), duration)
    seconds, overlap, start = float(seconds), float(overlap), float(start)
    if not all(math.isfinite(v) for v in (duration, end, seconds, overlap, start)) or not (1 <= seconds <= 3600 and 0 <= overlap < seconds and 0 <= start < end):
        raise ValueError('Thời lượng 1–3600 giây; phần trùng nhỏ hơn độ dài clip; khoảng cắt hợp lệ.')
    count = max(1, math.ceil(max(0, end-start-seconds)/(seconds-overlap))+1)
    if count > 2000: raise ValueError('Tối đa 2000 clip/lần.')
    return [(start+i*(seconds-overlap), min(seconds,end-start-i*(seconds-overlap))) for i in range(count)]


def split_video(path, parent, seconds, overlap, layout, resolution, start, end, notify, cancel):
    p = Path(path).expanduser().resolve()
    if not p.is_file(): raise ValueError('Chọn file video có sẵn trên máy.')
    duration = probe_duration(p)
    segments = plan_segments(duration, seconds, overlap, start, end)
    if layout not in ('Original', 'Vertical pad', 'Vertical crop') or resolution not in (720,1080): raise ValueError('Chọn khung hình hợp lệ.')
    f = binary('ffmpeg'); out = output_folder(parent,'clips'); manifest=[]
    w,h = resolution, resolution*16//9
    filters = {'Original':'scale=trunc(iw/2)*2:trunc(ih/2)*2,setsar=1',
               'Vertical pad': 'scale=%d:%d:force_original_aspect_ratio=decrease:force_divisible_by=2,pad=%d:%d:(ow-iw)/2:(oh-ih)/2:black,setsar=1' % (w,h,w,h),
               'Vertical crop': 'scale=%d:%d:force_original_aspect_ratio=increase,crop=%d:%d,setsar=1' % (w,h,w,h)}
    for i,(pos,length) in enumerate(segments,1):
        if cancel.is_set(): raise RuntimeError('Đã hủy; clip hoàn thành vẫn được giữ.')
        notify('Đang xuất clip %d/%d' % (i,len(segments)),100*(i-1)/len(segments))
        dest=out/('clip_%03d.mp4'%i); temp=out/('clip_%03d.partial.mp4'%i)
        try:
            run_process([f,'-nostdin','-hide_banner','-loglevel','error','-y','-ss',str(pos),'-i',str(p),'-t',str(length),'-map','0:v:0','-map','0:a:0?','-vf',filters[layout],'-c:v','libx264','-preset','fast','-crf','22','-pix_fmt','yuv420p','-c:a','aac','-b:a','128k','-movflags','+faststart',str(temp)],notify,cancel)
            temp.replace(dest)
            manifest.append({'file':dest.name,'start_seconds':round(pos,3),'duration_seconds':round(length,3)})
            (out/'clips.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
        finally:
            if temp.exists(): temp.unlink()
    notify('Đã xuất %d clip' % len(manifest),100)
    return out
