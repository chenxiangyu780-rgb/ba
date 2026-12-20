import requests, json, re, sys, pathlib, plistlib
from urllib.parse import urlparse
workflow=plistlib.loads(pathlib.Path('work/DouyinSave4_unsigned.shortcut').read_bytes())['WFWorkflowActions']
def p(i):
    return workflow[i]['WFWorkflowActionParameters']
def match(i,s):
    return re.findall(p(i)['WFMatchTextPattern'],s)
head={i['WFKey']['Value']['string']:i['WFValue']['Value']['string'] for i in p(31)['WFHTTPHeaders']['Value']['WFDictionaryFieldValueItems']}

from concurrent.futures import ThreadPoolExecutor
def run(target):
    def fetch(url,refer):
        h=dict(head)
        h.update({'Accept':'application/json, text/plain, */*','Referer':refer})
        z=requests.get(url,headers=h,timeout=12)
        if not z.content or not z.text.startswith('{'):
            print(n, 'no json',z.status_code,len(z.content),urlparse(url).path)
            return
        d=z.json()
        pics=next((a['images'] for a in ((d.get('aweme_details') or [])+[d.get('aweme_detail')]) if a and a.get('images')),[])
        print(n,urlparse(url).path,len(pics),sum(1 for x in pics if x.get('video')),d.get('filter_list'))
        if pics:
            pathlib.Path('work/detail'+n+'.json').write_bytes(z.content)
            for pic in pics:
                if pic.get('video'):
                    v=pic['video'];print(n,'fields',list(v),str((v.get('play_addr') or {}).get('uri'))[:38],str((v.get('play_addr') or {}).get('url_list'))[:100]);break
    if target.isnumeric(): n=target
    else:
        z=requests.get('https://v.douyin.com/'+target+'/',headers=head,timeout=15)
        if not match(21,z.url):
            print(target,z.status_code,urlparse(z.url).path[:48]);return
        n=match(21,z.url)[0]
    print(target,n)
    z=requests.get('https://www.iesdouyin.com/share/video/'+n+'/',headers=head,timeout=15)
    s=z.content.decode('utf8')
    info=re.findall('"webId":"([0-9]+)"',s)
    if s.count('"images":['):pathlib.Path('work/mob'+n+'.html').write_text(s,encoding='utf8')
    print(n, 'webid',bool(info),'images',s.count('"images":['),'play_addr',s.count('"play_addr"'))
    ids=('&web_id='+info[0]+'&device_id='+info[0]) if info else ''
    fetch('https://www.iesdouyin.com/web/api/v2/aweme/slidesinfo/?reflow_source=reflow_page&aweme_ids=%5B'+n+'%5D&request_source=200'+ids,'https://www.iesdouyin.com/share/slides/'+n+'/')
def task(t):
    try:run(t)
    except Exception as e:print(t,type(e))
with ThreadPoolExecutor(3) as ex:
    list(ex.map(task,sys.argv[1:]))
