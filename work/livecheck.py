from probe_live import *
from PIL import Image
import io,subprocess,imageio_ffmpeg
if len(sys.argv)!=3 or not re.fullmatch('[0-9]{15,22}',sys.argv[2]):raise SystemExit('Expected mode (desk or mob) and post ID')
num=sys.argv[2]
def test(m):
    if m=='desk':
        h={'User-Agent':'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/139.0.0.0 Safari/537.36','Accept':'text/html,application/xhtml+xml,*/*'}
        r=requests.get('https://www.douyin.com/note/'+num,headers=h,timeout=20)
        s=r.content.decode('utf8','replace')
        print(r.status_code,urlparse(r.url).path,len(s),[(k,s.count(k)) for k in ['playAddr','play_addr','images','live_photo','videoId','video_id','__pace_f','RENDER_DATA',num]], re.findall('<title>(.*?)</title>',s)[:1])
        if num in s:pathlib.Path('work/liveweb.html').write_bytes(r.content)
        return
    if pathlib.Path('work/mob'+num+'.html').exists():
        s=pathlib.Path('work/mob'+num+'.html').read_text(encoding='utf8')
    else:
        page=requests.get('https://www.iesdouyin.com/share/video/'+num+'/',headers=head,timeout=20)
        s=page.content.decode('utf8')
        pathlib.Path('work/mob'+num+'.html').write_bytes(page.content)
    r=json.JSONDecoder().raw_decode(s.split('window._ROUTER_DATA = ')[1])[0]['loaderData']
    a=next(v['videoInfoRes']['item_list'][0] for v in r.values() if v and 'videoInfoRes' in v)
    v=a['video']
    print('top level video',v.keys(),v.get('duration'), v.get('width'),v.get('height'), (v.get('play_addr') or {}).get('uri'),a.get('duration'))
    print('keys',list(a),'id',match(89,s))
    for pic in a['images']:
        print('image',pic['width'],pic['height'],urlparse(pic['url_list'][0]).path[-48:])
        data=requests.get(pic['url_list'][0],timeout=15).content
        im=Image.open(io.BytesIO(data))
        print('file',im.format,im.size,im.n_frames,len(data),data.find(b'ftyp'),data.find(b'MotionPhoto'))
    for vid in set(match(89,s)):
        target=p(104)['WFURL']['Value']['string'].replace('\ufffc',vid)
        with requests.get(target,stream=True,timeout=16) as stream:
            print(stream.status_code,stream.headers.get('Content-Type'),stream.headers.get('Content-Length'))
            if stream.headers.get('Content-Type','').startswith('video') and int(stream.headers.get('Content-Length',0))<25000000:
                d=stream.raw.read(25000000)
                res=subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(),'-hide_banner','-i','pipe:0','-t','5','-vf','fps=4,scale=64:64','-f','framemd5','pipe:1'],input=d,capture_output=True)
                print(res.stderr.decode('utf8','replace')[:1100],len(set(x[-32:] for x in res.stdout.splitlines() if x.startswith(b'0,'))))
test(sys.argv[1])
