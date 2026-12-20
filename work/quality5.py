from pathlib import Path
import requests,cv2,re,sys
if len(sys.argv)!=2 or not re.fullmatch(r'[a-zA-Z0-9_-]{12,96}',sys.argv[1]):raise SystemExit('Expected a video ID')
from concurrent.futures import ThreadPoolExecutor
def get(r):
    u='https://www.iesdouyin.com/aweme/v1/play/?video_id=' + sys.argv[1] + '&ratio='+r+'&line=0'
    try:
        resp=requests.get(u,timeout=12)
        if resp.content[4:8]!=b'ftyp':
            print(r,'not mp4',resp.status_code);return
        path='work/live-'+r+'.mp4'
        Path(path).write_bytes(resp.content)
        c=cv2.VideoCapture(path)
        print(r,len(resp.content),c.get(3),c.get(4),c.get(7),c.get(5))
        c.release()
    except Exception as exc:print(type(exc).__name__)
with ThreadPoolExecutor(2) as ex:list(ex.map(get,['1080p','default']))
