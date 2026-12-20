from probe_live import *
from PIL import Image
from concurrent.futures import ThreadPoolExecutor
import io
s=pathlib.Path(sys.argv[1]).read_text(encoding='utf8')
r=json.JSONDecoder().raw_decode(s.split('window._ROUTER_DATA = ')[1])[0]['loaderData']
a=next(v['videoInfoRes']['item_list'][0] for v in r.values() if v and 'videoInfoRes' in v)
def test(addr):
    try:
        data=requests.get(addr,timeout=12).content
        im=Image.open(io.BytesIO(data))
        print('file',im.format,im.size,getattr(im,'n_frames',1),len(data),[k for k in (b'ftyp',b'moov',b'MotionPhoto',b'MicroVideo',b'mdat') if k in data],len(data)-data.rfind(b'\xff\xd9')-2 if im.format=='JPEG' else '')
    except Exception as e:print(type(e))
with ThreadPoolExecutor(4) as ex:
    list(ex.map(test,a['images'][0]['url_list']))
