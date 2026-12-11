from tempfile import TemporaryDirectory
from pathlib import Path
from unittest.mock import patch
import json, threading, subprocess
import video_tools as v

assert v.youtube_id('https://youtu.be/abcdefghijk')=='abcdefghijk'
assert v.youtube_id('https://www.youtube.com/shorts/abcdefghijk')=='abcdefghijk'
for url in ['http://youtu.be/abcdefghijk','https://youtube.com.evil.test/watch?v=abcdefghijk','https://youtube.com/playlist?list=1','https://youtube.com/watch?v=bad']:
    try:v.youtube_id(url)
    except ValueError:pass
    else:raise AssertionError(url)
try:v.download_youtube('https://youtu.be/abcdefghijk','.',720,'',False,lambda *_:None,threading.Event())
except ValueError:pass
else:raise AssertionError('authorization')
assert v.plan_segments(125,60)==[(0.,60.),(60.,60.),(120.,5.)]
assert v.plan_segments(120,60,10)==[(0.,60.),(50.,60.),(100.,20.)]
print('PASS URL validation, authorization, segment plan')
with TemporaryDirectory() as d:
    root=Path(d);src=root/'sample.mp4'; ff=v.binary('ffmpeg');subprocess.run([ff,'-hide_banner','-loglevel','error','-y','-f','lavfi','-i','color=c=blue:s=320x180:r=24:d=5','-f','lavfi','-i','sine=frequency=440:duration=5','-c:v','libx264','-c:a','aac','-shortest',str(src)],check=True)
    out=v.split_video(src,root,2,0,'Original',720,0,None,lambda *_:None,threading.Event()); clips=sorted(out.glob('*.mp4'));assert len(clips)==3;assert len(json.loads((out/'clips.json').read_text()))==3
    assert all(abs(v.probe_duration(p)-expected)<.15 for p,expected in zip(clips,[2,2,1]))
    out=v.split_video(src,root,2,0,'Vertical pad',720,0,2,lambda *_:None,threading.Event());assert len(list(out.glob('*.mp4')))==1
    def mock_run(args,notify,cancel,cwd):
        assert '--no-playlist' in args and '--no-cookies' in args and args[-1]=='https://www.youtube.com/watch?v=abcdefghijk'
        (Path(cwd)/'example.mp4').write_bytes(b'mock')
    with patch.object(v,'binary',side_effect=lambda name,custom='':'/usr/bin/'+name),patch.object(v,'run_process',side_effect=mock_run):
        out=v.download_youtube('https://youtu.be/abcdefghijk',root,720,'',True,lambda *_:None,threading.Event());assert (out/'example.mp4').exists()
print('PASS actual FFmpeg splitting, vertical pad, manifest; downloader command mocked only')
