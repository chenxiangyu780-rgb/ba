from probe_live import *
def get(n,name):
    s=pathlib.Path('work/'+name+'.html').read_text(encoding='utf8')
    r=json.JSONDecoder().raw_decode(s.split('window._ROUTER_DATA = ')[1])[0]['loaderData']
    a=next(v for v in r.values() if v and 'videoInfoRes' in v)
    print(name, list(a),bool(a.get("webId")))
    params={'reflow_source':'reflow_page','aweme_ids':'['+n+']','request_source':'200'}
    if a.get('webId'):params.update(web_id=a['webId'],device_id=a['webId'])
    h=dict(head)
    h['Accept']='application/json, text/plain, */*'
    h['Referer']='https://www.iesdouyin.com/share/slides/'+n+'/'
    z=requests.get('https://www.iesdouyin.com/web/api/v2/aweme/slidesinfo/',params=params,headers=h, timeout=15)
    print(z.status_code,len(z.content),z.headers.get('Content-Type'),z.text[:55])
    if z.content and z.text.startswith('{'):
        d=z.json()
        print(list(d))
        for i in d.get('aweme_details') or []:
            print(i['aweme_id'],[(list(pic),list((pic.get('video') or {}).keys())) for pic in (i.get('images') or [])[:2]])
        pathlib.Path('work/slides'+name+'.json').write_bytes(z.content)
if __name__=='__main__':
    if len(sys.argv)!=3 or not re.fullmatch('[0-9]{15,22}',sys.argv[1]) or not re.fullmatch('[A-Za-z0-9_-]+',sys.argv[2]):raise SystemExit('Expected post ID and HTML file stem in work/')
    get(sys.argv[1],sys.argv[2])
