import ast
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch, Mock
from interview_engine import Interview, BANK, ai_reply

for role in BANK:
    s=Interview(role,'Intern',8)
    for i in range(8):
        assert s.question and not s.finished
        f,n=s.offline_result('Sample response');s.accept('Sample response',f,n,'Offline')
    assert s.finished and len(s.turns)==8 and not s.question
    with TemporaryDirectory() as tmp:
        a=s.export(tmp);b=s.export(tmp);assert a!=b
        data=json.loads((a/'interview.json').read_text(encoding='utf-8'));assert data['completed']==8 and data['role']==role
        assert (a/'interview.txt').is_file()
print('PASS offline: all four roles, eight turns, completion, export and non-overwrite')
s=Interview('Java Backend','Fresher',5);f,n=s.skip_result();s.accept('[Bỏ qua]',f,n,'Offline');s.end();assert s.finished and len(s.turns)==1
print('PASS skip and early finish')
response=Mock();response.__enter__=Mock(return_value=response);response.__exit__=Mock(return_value=False)
response.read.return_value=json.dumps({'choices':[{'message':{'content':json.dumps({'feedback':'Good example','next_question':'Explain transaction.'})}}]}).encode()
opener=Mock();opener.open.return_value=response
with patch('interview_engine.urllib.request.build_opener',return_value=opener):
    assert ai_reply('Groq','test-model','fake-key','Java Backend','Intern',[],'Q','A',2)==('Good example','Explain transaction.')
    req=opener.open.call_args[0][0];body=json.loads(req.data);assert body['model']=='test-model' and 'fake-key' not in req.data.decode()
    assert ai_reply('Groq','test-model','fake-key','Java Backend','Intern',[],'Q','A',0)[1]==''
    response.read.return_value=b'{}'
    try:ai_reply('Groq','test-model','fake-key','Java Backend','Intern',[],'Q','A',1)
    except RuntimeError:pass
    else:raise AssertionError('malformed API response accepted')
print('PASS mocked AI API: payload, structured response, final question, malformed response')
for p in Path(__file__).parent.glob('*.py'):ast.parse(p.read_text(encoding='utf-8'),feature_version=(3,8))
print('PASS Python 3.8 grammar (not runtime)')
