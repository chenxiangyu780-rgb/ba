from pathlib import Path
import sys,re,plistlib,json,requests
import check_signed as check
local=Path('work/DouyinSave4_unsigned.shortcut')
ls=plistlib.loads(local.read_bytes())['WFWorkflowActions']
def p(i):return ls[i].get('WFWorkflowActionParameters',{})
def match(i,s):return re.findall(p(i)['WFMatchTextPattern'],s)
def fill(i,k,*args):
    a=p(i)[k]['Value']['string']
    for x in args:a=a.replace('\ufffc',x,1)
    assert '\ufffc' not in a
    return a
def prop(d,i):return d.get(p(i)['WFDictionaryKey'])
def readrows(name):
    ss=Path('work/'+name+'.html').read_text(encoding='utf8')
    row=match(44,ss)[0]
    data=json.loads(re.sub(p(64)['WFReplaceTextFind'],p(64)['WFReplaceTextReplace'].replace('$1',r'\1'),row))
    pics=prop(data,66)
    assert all(match(115,prop(pic,113)[0]) for pic in pics)
    return pics
def videos(items):
    v=[]
    for item in items:
        body=prop(item,132)
        if not body:continue
        stream=prop(body,135)
        if not stream:continue
        uid=prop(stream,138) or ''
        url=fill(143,'WFTextActionText',uid) if match(139,uid) else None
        src=prop(stream,148)
        if src and match(151,src[0]):url=src[0]
        if url:v.append(url)
    return v
def tests():
    uuids=set()
    for i in range(len(ls)):
        for ref in re.findall('"OutputUUID": "([^"]+)"',json.dumps(p(i))):assert ref in uuids
        if 'UUID' in p(i):uuids.add(p(i)['UUID'])
    for i,j in [(120,119),(164,163),(187,186),(224,217)]:
        assert p(i)['WFInput']['Value']['OutputUUID']==p(j)['UUID']
    assert p(163)['WFInput']['Value']['OutputUUID']==p(161)['UUID']
    assert len(readrows('livepage'))==1
    assert len(readrows('albumcheck'))==15
    assert len(readrows('pair'))==2
    assert not videos(readrows('livepage'))
    info=json.loads(Path('work/slidesalbumcheck.json').read_bytes())
    pics=prop(prop(info,87)[0],91)
    assert not videos(pics) and len(pics)==15
    html=Path('work/page2.html').read_text(encoding='utf8')
    vid=match(202,html)[0]
    assert not match(44,html)
    assert fill(217,'WFURL',vid).startswith('https://www.iesdouyin.com/aweme/v1/play/')
    fake=[pics[0],dict(pics[1],video={'play_addr':{'uri':vid}}),dict(pics[2],video={'play_addr':{'url_list':['https://v3.douyinvod.com/path/movie.mp4']}}),dict(pics[3],video={'play_addr':{'url_list':['https://v3.douyinvod.com/bgm.mp3']}})]
    assert len(videos(fake))==2
    assert not match(151,'https://www.douyin.com.example.org/video.mp4')
    assert not match(151,'https://www.douyin.com/aweme/v1/playwm/')
    print('Static checks: references, photos, video, mixed slide fixture, audio rejection passed.')
def verify():
    path=Path('outputs/DouyinSave4.shortcut')
    assert path.read_bytes().startswith(b'AEA1')
    a,la=check.import_local(local.read_bytes())
    b,lb=check.import_local(path.read_bytes())
    aa,bb=check.canonical(a),check.canonical(b)
    if aa!=bb:
        import difflib
        print('\n'.join(difflib.unified_diff(aa,bb,n=0))[:1450])
        raise RuntimeError('Mismatch')
    print('Verified same V4 actions in signed shortcut and local build.')
tests()
if 'verify' in sys.argv:verify()
