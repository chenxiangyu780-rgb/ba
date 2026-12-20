import requests, sys, pathlib, json
from urllib.parse import urlsplit
def test(label, url):
    r=requests.get('https://ynvan.com/api/parse',params={'url':url},timeout=40)
    print(label,r.status_code,len(r.content),r.headers.get('Content-Type'),urlsplit(r.url).hostname)
    if r.status_code!=200:print(r.text[:110]);return
    j=r.json()
    a=j.get('data') or {}
    print(j.get('code'),list(a),str(j.get('msg'))[:90])
    for k,v in a.items():
        if isinstance(v,list) and v:
            print(k,len(v),list(v[0])[:20] if type(v[0])==dict else str(v[0])[:40])
        if type(v)==str and v.startswith('http'):print(k,urlsplit(v).hostname)
    pathlib.Path('work/yn6'+label+'.json').write_bytes(r.content)
if __name__=='__main__':
    if len(sys.argv)!=3 or sys.argv[1]!='--send-to-ynvan' or urlsplit(sys.argv[2]).hostname not in ('v.douyin.com','www.douyin.com'):
        raise SystemExit('Optional external test: --send-to-ynvan <public Douyin URL>. This sends that URL to ynvan.com.')
    test('demo',sys.argv[2])
