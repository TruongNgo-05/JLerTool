"""Small local workspace store; never logs documents, answers, URLs or credentials."""
from pathlib import Path
from datetime import datetime
import json, tempfile, os
HOME=Path.home()/'.jler_toolbox'

def read(path):
    try:
        x=json.loads(path.read_text(encoding='utf-8'));return x if isinstance(x,list) else []
    except (OSError,ValueError):return []

def record(tool,status):
    path=HOME/'activity.json'; tmp=None
    try:
        HOME.mkdir(parents=True,exist_ok=True)
        rows=read(path);rows.append({'tool':str(tool),'status':str(status),'time':datetime.now().isoformat(timespec='seconds')})
        with tempfile.NamedTemporaryFile(mode='w',encoding='utf-8',dir=HOME,delete=False) as f:
            tmp=Path(f.name);json.dump(rows[-200:],f,ensure_ascii=False,indent=2)
        os.replace(tmp,path)
    except OSError:pass
    finally:
        if tmp and tmp.exists():
            try:tmp.unlink()
            except OSError:pass

def history():return read(HOME/'activity.json')
def clear():
    p=HOME/'activity.json'
    if p.exists():p.unlink()
