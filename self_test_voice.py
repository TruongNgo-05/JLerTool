import io, json, wave, types, sys
from unittest.mock import patch
from voice_engine import Recorder, Speaker, wav_bytes, transcribe
raw=b'\x01\x00'*16000
with wave.open(io.BytesIO(wav_bytes(raw)),'rb') as f:
    assert f.getframerate()==16000 and f.getnchannels()==1 and f.getnframes()==16000
class Stream:
    def __init__(self,**kw):self.cb=kw['callback']
    def start(self):self.cb(raw,16000,None,None)
    def stop(self):pass
    def close(self):pass
with patch.dict(sys.modules,{'sounddevice':types.SimpleNamespace(query_devices=lambda **kw:{'default_samplerate':16000},RawInputStream=Stream)}):
    r=Recorder();r.start();audio=r.stop();assert len(audio)==len(raw)+44 and r.stream is None and not r.frames
class Result:
    def __enter__(self):return self
    def __exit__(self,*a):pass
    def read(self,*a):return json.dumps({'text':'Xin chào, em là lập trình viên.'}).encode()
class Opener:
    def open(self,req,timeout):
        assert req.full_url=='https://api.groq.com/openai/v1/audio/transcriptions';assert req.get_header('Authorization')=='Bearer test-key';assert b'whisper-large-v3-turbo' in req.data and b'answer.wav' in req.data and audio in req.data;return Result()
with patch('voice_engine.urllib.request.build_opener',return_value=Opener()):assert transcribe(audio,'test-key').startswith('Xin chào')
class Process:
    returncode=0
    def communicate(self,payload,timeout):assert payload.decode()=='Xin chào';return b'',b''
with patch('voice_engine.shutil.which',return_value='/usr/bin/espeak'),patch('voice_engine.subprocess.Popen',return_value=Process()) as launch:
    Speaker().speak('Xin chào');assert '--stdin' in launch.call_args.args[0]
print('PASS voice: WAV, simulated microphone, mocked Groq multipart + Vietnamese transcript, mocked TTS subprocess')
