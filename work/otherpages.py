from probe_live import *
from concurrent.futures import ThreadPoolExecutor
if len(sys.argv)!=3 or not re.fullmatch('[0-9]{15,22}',sys.argv[1]) or not re.fullmatch('[A-Za-z0-9_-]{3,80}',sys.argv[2]):raise SystemExit('Expected post ID and short link code')
num=sys.argv[1]
def getpage(url):
    try:
        res=requests.get(url,headers=head,timeout=13)
        for r in res.history+[res]:
            s=r.content.decode('utf8','ignore')
            print(urlparse(r.url).hostname,urlparse(r.url).path,r.status_code,len(s),[(k,s.count(k)) for k in ['.mp4','play_addr','playAddr','live_photo','videoId','video_id','image_video','playwm','aweme/v1/play','_ROUTER_DATA',num] if k in s],re.findall('<title>(.*?)</title>',s)[:1])
            if num in s and len(s)>2000:
                pathlib.Path('work/morelive'+str(len(s))+'.html').write_text(s,encoding='utf8')
    except Exception as e: print(type(e))
with ThreadPoolExecutor(3) as ex:
    list(ex.map(getpage,['https://v.douyin.com/' + sys.argv[2] + '/','https://www.iesdouyin.com/share/note/'+num+'/','https://www.douyin.com/note/'+num]))
