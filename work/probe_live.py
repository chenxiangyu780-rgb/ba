import requests, json, re, sys, pathlib, plistlib
from urllib.parse import urlparse
workflow=plistlib.loads(pathlib.Path('work/DouyinSave3_unsigned.shortcut').read_bytes())['WFWorkflowActions']
def p(i):
    return workflow[i]['WFWorkflowActionParameters']
def match(i,s):
    return re.findall(p(i)['WFMatchTextPattern'],s)
head={i['WFKey']['Value']['string']:i['WFValue']['Value']['string'] for i in p(31)['WFHTTPHeaders']['Value']['WFDictionaryFieldValueItems']}
def check_data(s):
    if 'window._ROUTER_DATA = ' not in s:
        print('no router data')
        return
    r=json.JSONDecoder().raw_decode(s.split('window._ROUTER_DATA = ')[1])[0]['loaderData']
    items=next((v['videoInfoRes'].get('item_list') for v in r.values() if v and 'videoInfoRes' in v),[]) or []
    for a in items:
        pics=a.get('images') or []
        print('post type', a.get('aweme_type'), 'photos',len(pics), 'photo fields',sorted(set(k for it in pics for k in it)))
        print('video fields', [k for k in a if any(m in k for m in ('video','live','motion'))])
        for i,pic in enumerate(pics):
            v=pic.get('video') or {}
            if v:
                print(i,'video keys',list(v.keys()),'play',list((v.get('play_addr') or {}).keys()))
def probe(link):
    url=match(2,link)[0]
    if urlparse(url).hostname=='v.douyin.com':
        url=requests.get(url,headers=head,timeout=15).url
    num=match(21,url)[0]
    print('type',urlparse(url).path.split('/')[-2],num)
    page=requests.get('https://www.iesdouyin.com/share/video/'+num+'/',headers=head,timeout=20)
    check_data(page.content.decode('utf-8'))
if __name__!='__main__':
    pass
elif len(sys.argv)>1:
    probe(sys.argv[1])
else:
    check_data(pathlib.Path('work/albumcheck.html').read_text(encoding='utf-8'))
