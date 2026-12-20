from pathlib import Path
import sys,re,json,plistlib,requests
from concurrent.futures import ThreadPoolExecutor
import check_signed as check
local=Path('work/DouyinSave3_unsigned.shortcut')
lst=plistlib.loads(local.read_bytes())['WFWorkflowActions']
def p(i):return lst[i].get('WFWorkflowActionParameters',{})
def match(i,s):return re.findall(p(i)['WFMatchTextPattern'],s)
def url(i,k,v):return p(i)[k]['Value']['string'].replace('\ufffc',v)
def pictures(s):
    result=match(44,s)
    if not result:return []
    obj=json.loads(re.sub(p(47)['WFReplaceTextFind'],p(47)['WFReplaceTextReplace'].replace('$1',r'\1'),result[0]))
    return [o[p(55)['WFDictionaryKey']][0] for o in obj[p(49)['WFDictionaryKey']] if match(57,o['url_list'][0])]
def img(addr):
    with requests.get(addr,stream=True,timeout=15) as r:
        data=next(r.iter_content(256),b'')
        assert r.ok and r.headers['Content-Type'].startswith('image/') and (data[8:12]==b'WEBP' or data[:2]==b'\xff\xd8' or data[1:4]==b'PNG'),(r.status_code,r.headers.get('Content-Type'))
        return r.headers['Content-Type']
def testlink(link):
    a=match(2,link)[0]
    result=requests.get(a,headers={'User-Agent':'Shortcuts/3106.0.3 CFNetwork/1496.0.7 Darwin/23.5.0'},timeout=15)
    ids=match(21,result.url)
    assert ids,result.url[:60]
    page=url(26,'WFTextActionText',ids[0])
    head={i['WFKey']['Value']['string']:i['WFValue']['Value']['string'] for i in p(31)['WFHTTPHeaders']['Value']['WFDictionaryFieldValueItems']}
    s=requests.get(page,headers=head,timeout=15).content.decode('utf8')
    assert match(35,s)
    pics=pictures(s)
    if pics:
        assert len(pics)==15
        with ThreadPoolExecutor(4) as ex:
            out=list(ex.map(img,pics))
        print('Validated images', len(out),set(out))
        return
    assert not match(20,result.url)
    v=match(89,s)
    assert v and len(set(v))==1
    target=url(104,'WFURL',v[0])
    with requests.get(target,stream=True,headers={'Range':'bytes=0-255'},timeout=15) as r:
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
    print('PASS: AEA1 content matches V3 local build.')
uuids=set()
for i in range(len(lst)):
    for ref in re.findall('"OutputUUID": "([^"]+)"',json.dumps(p(i))):assert ref in uuids
    if 'UUID' in p(i):uuids.add(p(i)['UUID'])
for n in ['video','note','slides']:
    a='https://www.douyin.com/'+n+'/7000000000000009226'
    assert match(21,match(2,a)[0])==['7000000000000009226']
for n in ['page2','pageShort','page']:
    s=Path('work/'+n+'.html').read_text(encoding='utf8')
    assert not pictures(s) and len(set(match(89,s)))==1
s=Path('work/albumcheck.html').read_text(encoding='utf8')
arr=json.JSONDecoder().raw_decode(s.split('"images":',1)[1].lstrip())[0]
assert len(pictures(s))==len(arr)==15 and pictures(s)==[e['url_list'][0] for e in arr]
assert pictures(json.dumps({'images':arr[:1]}))==[arr[0]['url_list'][0]]
assert not any(match(57,e['download_url_list'][0]) for e in arr)
print('Static tests passed. 15-image, single-image fixture, video and URL formats.')
for a in sys.argv[1:]:
    if a.startswith('https://v.douyin.com/'):testlink(a)
    else:compare(a)
