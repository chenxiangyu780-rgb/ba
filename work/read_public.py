"""Inspect shared shortcut metadata and action lists without running them."""
from pathlib import Path
import sys, plistlib, re, json
from urllib.parse import urlsplit
from concurrent.futures import ThreadPoolExecutor
import requests
def inspect(uid):
    out=[]
    assert re.fullmatch('[a-f0-9]{32}',uid)
    rec=requests.get('https://www.icloud.com/shortcuts/api/records/'+uid, timeout=14)
    if not rec.ok:return [uid,rec.status_code]
    data=rec.json()
    if not data.get('fields'):return [uid,'unavailable']
    f={k:v['value'] for k,v in data['fields'].items() if 'value' in v}
    out.extend([uid, f.get('name'), f.get('signingStatus'),f.get('signingCertificateExpirationDate')])
    for key in ['shortcut','signedShortcut']:
        if not f.get(key): continue
        url=f[key]['downloadURL']
        parts=urlsplit(url)
        if parts.scheme!='https' or not parts.hostname.endswith(('.icloud.com','.icloud-content.com','.apple.com','.icloud.com.cn','.icloud-content.com.cn')):
            out.append(parts.hostname)
            continue
        res=requests.get(url,timeout=22)
        out.append([key,res.status_code,len(res.content),res.content[:6].decode(errors='replace')])
        if res.ok and key=='shortcut':
            plist=plistlib.loads(res.content)
            actions=plist['WFWorkflowActions']
            simple=[(x['WFWorkflowActionIdentifier'].replace('is.workflow.actions.',''),x.get('WFWorkflowActionParameters',{})) for x in actions]
            t=json.dumps(simple,ensure_ascii=False,default=str,indent=2)
            Path('work/'+uid+'.json').write_text(t,encoding='utf8')
            out.extend([len(actions),sorted(set(x[0] for x in simple)),sorted(set(re.findall(r'https?://[^"\\/ ?#]+',t)))[:30]])
    return out
def main(uid):
    try:print(inspect(uid))
    except Exception as e:print(uid,type(e).__name__)
if __name__=='__main__':
    with ThreadPoolExecutor(4) as pool: list(pool.map(main,sys.argv[1:]))
