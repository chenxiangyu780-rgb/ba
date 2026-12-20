from pathlib import Path
import requests, re, sys, plistlib
from urllib.parse import urlsplit
from concurrent.futures import ThreadPoolExecutor
from probe import ua, default
aa=plistlib.load(open('work/DouyinSave_unsigned.shortcut','rb'))['WFWorkflowActions']
def p(i):return aa[i]['WFWorkflowActionParameters']
link=p(2)['WFMatchTextPattern']
video=p(14)['WFMatchTextPattern']
def correct_url(s):
    u=re.search(link,s)
    if not u:return None
    u=u.group(0)
    for i in [10,11]:
        u=re.sub(p(i)['WFReplaceTextFind'],p(i)['WFReplaceTextReplace'].replace('$1',r'\1'),u)
    return u
def run(name,raw,mobile):
    u=correct_url(raw)
    if not u:
        print(name,'unrecognized')
        return
    try:
        r=requests.get(u,headers={'User-Agent':ua if mobile else default},timeout=12)
        s=r.content.decode('utf8',errors='replace')
        out=[name,r.status_code,[(urlsplit(i.url).hostname,urlsplit(i.url).path[:42]) for i in r.history+[r]],len(s)]
        out.append([s.count(x) for x in ['_ROUTER_DATA','play_addr','playwm','video_id=']])
        out.append(len(re.findall(video,s)))
        out.append(len(re.findall(video,re.sub('(?is)<script.*?</script>','',s))))
        print(out)
    except Exception as e: print(name, type(e).__name__)
if __name__=='__main__':
    pairs=sys.argv[1:]
    jobs=[(str(i)+(' mobile' if m else ' standard'),x,m) for i,x in enumerate(pairs) for m in [True,False]]
    with ThreadPoolExecutor(max_workers=4) as pool:list(pool.map(lambda a:run(*a),jobs))
