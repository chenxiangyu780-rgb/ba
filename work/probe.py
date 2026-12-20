import concurrent.futures as futures
import requests, re
from pathlib import Path
from urllib.parse import urlparse
ua="Mozilla/5.0 (iPhone; CPU iPhone OS 17_6 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.6 Mobile/15E148 Safari/604.1"
default="Shortcuts/3106.0.3 CFNetwork/1496.0.7 Darwin/23.5.0"
def check(name,url,method='GET',agent=ua,video=False):
    try:
        headers={'User-Agent':agent} if agent else {}
        if video:headers['Range']='bytes=0-255'
        with requests.request(method,url,headers=headers,allow_redirects=True,stream=True,timeout=13) as r:
            data=next(r.iter_content(256),b'') if video else r.content
            result=[name, r.status_code, urlparse(r.url).netloc, urlparse(r.url).path[:40],r.headers.get('Content-Type'),len(data),data.count(b'play_addr')]
            if video:result.append(data[:24])
            if name.startswith('page') and r.ok:Path('work/'+name+'.html').write_bytes(data)
            if name=='status':result.append(re.sub(r'\s+',' ',re.sub(r'<[^>]+>','',data.decode('utf8','ignore')))[:450])
            print(result)
    except Exception as e: print(name,str(e)[:100])
if __name__=='__main__':
    import sys
    for i, url in enumerate(sys.argv[1:]):
        if urlparse(url).hostname in ('www.iesdouyin.com','www.douyin.com','v.douyin.com'):
            check('page'+str(i),url)
