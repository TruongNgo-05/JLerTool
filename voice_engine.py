"""Push-to-talk: audio held in RAM, uploaded only after explicit confirmation."""
import io, json, locale, os, shutil, subprocess, threading, urllib.request, urllib.error, uuid, wave
from interview_engine import NoRedirect

RATE=16000; MAX_SECONDS=60
class Recorder:
    def __init__(self): self.stream=None; self.frames=[]; self.size=0; self.lock=threading.Lock(); self.rate=RATE
    def start(self):
        import sounddevice as sd
        self.frames=[];self.size=0
        # Some Windows audio devices only accept their native sampling rate.
        self.rate=int(sd.query_devices(kind='input')['default_samplerate'])
        def callback(data, frames, time, status):
            with self.lock:
                room=self.rate*2*MAX_SECONDS-self.size
                if room>0:
                    chunk=bytes(data)[:room];self.frames.append(chunk);self.size+=len(chunk)
        self.stream=sd.RawInputStream(samplerate=self.rate,channels=1,dtype='int16',callback=callback)
        try:self.stream.start()
        except Exception:
            self.stream.close();self.stream=None;raise
    def stop(self):
        try:
            if self.stream:
                try:self.stream.stop()
                finally:self.stream.close()
        finally:self.stream=None
        with self.lock:
            raw=b''.join(self.frames);self.frames=[];self.size=0
        return wav_bytes(raw,self.rate)

def wav_bytes(raw,rate=RATE):
    stream=io.BytesIO()
    with wave.open(stream,'wb') as f:
        f.setnchannels(1);f.setsampwidth(2);f.setframerate(rate);f.writeframes(raw)
    return stream.getvalue()

def transcribe(audio,key,language='vi',model='whisper-large-v3-turbo'):
    if not key.strip():raise ValueError('Cần API key Groq để nhận dạng giọng nói.')
    if language not in ('vi','en','auto'):raise ValueError('Ngôn ngữ không hợp lệ.')
    if model not in ('whisper-large-v3-turbo','whisper-large-v3'):raise ValueError('Model không hợp lệ.')
    boundary='JLer'+uuid.uuid4().hex
    fields={'model':model,'response_format':'json','temperature':'0'}
    if language!='auto':fields['language']=language
    data=b''.join(('--'+boundary+'\r\nContent-Disposition: form-data; name="'+k+'"\r\n\r\n'+v+'\r\n').encode() for k,v in fields.items())
    data+=('--'+boundary+'\r\nContent-Disposition: form-data; name="file"; filename="answer.wav"\r\nContent-Type: audio/wav\r\n\r\n').encode()+audio+('\r\n--'+boundary+'--\r\n').encode()
    req=urllib.request.Request('https://api.groq.com/openai/v1/audio/transcriptions',data=data,headers={'Authorization':'Bearer '+key.strip(),'Content-Type':'multipart/form-data; boundary='+boundary},method='POST')
    try:
        with urllib.request.build_opener(NoRedirect()).open(req,timeout=45) as res:obj=json.loads(res.read(1024*1024).decode('utf-8'))
        text=obj['text'].strip()
        if not text:raise RuntimeError('Không nhận được văn bản. Thử nói lại rõ hơn.')
        return text[:6000]
    except urllib.error.HTTPError as e:raise RuntimeError('Groq Speech trả HTTP %s. Kiểm tra key, quota và model.'%e.code) from None
    except (urllib.error.URLError,TimeoutError,OSError):raise RuntimeError('Không kết nối được dịch vụ nhận dạng giọng nói.') from None
    except (ValueError,KeyError,AttributeError,TypeError):raise RuntimeError('Phản hồi nhận dạng giọng nói không hợp lệ.') from None

# No text is interpolated into the PowerShell source. The utterance arrives through stdin.
PS=r'''$ErrorActionPreference='Stop'; Add-Type -AssemblyName System.Speech; $s=New-Object System.Speech.Synthesis.SpeechSynthesizer; try { $inputText=[Console]::In.ReadToEnd(); $v=$s.GetInstalledVoices() | Where-Object {$_.Enabled -and $_.VoiceInfo.Culture.TwoLetterISOLanguageName -eq 'vi'} | Select-Object -First 1; if($v){$s.SelectVoice($v.VoiceInfo.Name)}; $s.Rate=-1; $s.Speak($inputText) } finally {$s.Dispose()}'''
class Speaker:
    def __init__(self):self.process=None;self.lock=threading.Lock()
    def speak(self,text):
        if os.name=='nt':
            # PowerShell 5 reads stdin according to console encoding; set it explicitly.
            command=['powershell.exe','-NoProfile','-NonInteractive','-Command','[Console]::InputEncoding=[System.Text.UTF8Encoding]::new($false); '+PS]
            payload=text.encode('utf-8');flags=getattr(subprocess,'CREATE_NO_WINDOW',0)
        else:
            exe=shutil.which('espeak-ng') or shutil.which('espeak')
            if not exe:raise RuntimeError('Chưa có bộ đọc giọng nói trên hệ điều hành này.')
            command=[exe,'-v','vi','-s','145','--stdin'];payload=text.encode('utf-8');flags=0
        with self.lock:self.process=subprocess.Popen(command,stdin=subprocess.PIPE,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=flags);p=self.process
        try:p.communicate(payload,timeout=180)
        except subprocess.TimeoutExpired:p.kill();p.communicate();raise RuntimeError('Đọc câu hỏi quá thời gian.')
        finally:
            with self.lock:
                if self.process is p:self.process=None
        if p.returncode!=0:raise RuntimeError('Đã dừng hoặc không đọc được. Kiểm tra giọng nói và thiết bị âm thanh.')
    def stop(self):
        with self.lock:
            if self.process and self.process.poll() is None:self.process.terminate()
