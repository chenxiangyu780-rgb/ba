from pathlib import Path
from urllib.parse import urlsplit
import re, sys, plistlib, json
import requests
import check_signed as check
local=Path('work/DouyinSave2_unsigned.shortcut')
lst=plistlib.loads(local.read_bytes())['WFWorkflowActions']
def p(i): return lst[i].get('WFWorkflowActionParameters',{})
def match(i,s): return re.findall(p(i)['WFMatchTextPattern'],s)
def url(i,k,v):return p(i)[k]['Value']['string'].replace('\ufffc',v)
def verify():
    uuids=set()
    for i in range(len(lst)):
        for ref in re.findall('"OutputUUID": "([^"]+)"',json.dumps(p(i))):assert ref in uuids
        if 'UUID' in p(i):uuids.add(p(i)['UUID'])
    assert p(72)['WFInput']['Value']['OutputUUID']==p(65)['UUID']
    assert p(37)['ShowHeaders'] is True
    assert match(20,'https://www.douyin.com/note/7000000000000009226')
    assert match(27,'https://www.douyin.com/video/7000000000000009146')==['7000000000000009146']
    assert match(27,'https://www.douyin.com/jingxuan?modal_id=7000000000000009146')==['7000000000000009146']
    for name in ['page2','pageShort','page']:
        s=Path('work/'+name+'.html').read_text(encoding='utf8')
        ids=match(50,s)
        assert ids[0]==ids[1] and len(set(ids))==1
        assert match(50,s.replace('play_addr','unknown'))==[ids[0]]
        assert not match(41,re.sub('(?is)<script.*?</script>','',s))
    assert not match(50,Path('work/pageNote.html').read_text(encoding='utf8'))
    print('PASS',len(lst),'actions, variable references, video and album samples, raw-text fallback, both ID formats.')
def testlink(l):
    a=match(2,l)[0]
    result=requests.get(a,headers={'User-Agent':'Shortcuts/3106.0.3 CFNetwork/1496.0.7 Darwin/23.5.0'},timeout=12)
    expanded=result.url
    assert not match(20,expanded)
    ids=match(27,expanded)
    assert ids
    page=url(32,'WFTextActionText',ids[0])
    head={i['WFKey']['Value']['string']:i['WFValue']['Value']['string'] for i in p(37)['WFHTTPHeaders']['Value']['WFDictionaryFieldValueItems']}
    s=requests.get(page,headers=head,timeout=12).content.decode('utf8')
    v=match(50,s)
    assert v and len(set(v))==1
    print('Page:',page,'Video',v[0], 'times matched',len(v))
    target=url(65,'WFURL',v[0])
    with requests.get(target,stream=True,headers={'Range':'bytes=0-255'},timeout=12) as r:
        assert r.headers['Content-Type'].startswith('video/mp4')
        assert next(r.iter_content(256))[4:8]==b'ftyp'
        print('Validated mp4',r.status_code)
def compare(target):
    pl=Path(target).read_bytes()
    assert pl.startswith(b'AEA1')
    a,la=check.import_local(local.read_bytes())
    b,lb=check.import_local(pl)
    assert check.canonical(a)==check.canonical(b)
    assert any('ShowHeaders:true' in line and 'User-Agent' in line for line in lb.splitlines())
    print('PASS: AEA1 content matches v2 local build, no individual links.')
if __name__=='__main__':
    verify()
    for a in sys.argv[1:]:
        if a.startswith('https://v.douyin.com/'):testlink(a)
        else:compare(a)
