from pathlib import Path
import re,sys
s=Path('work/main.cherri').read_text(encoding='utf8')
lnk,vid=re.findall("matchText\\('([^']+)'",s)
http,normal=re.findall("replaceText\\('([^']+)'",s)
def link(text):
    m=re.search(lnk,text)
    if m is None: return ''
    a=re.sub(http, 'https:', m.group())
    return re.sub(normal,r'https://www.iesdouyin.com/share/video/\1/',a)
i='7000000000000001459'
short='https://v.douyin.com/Demo1234567/'
canonical='https://www.iesdouyin.com/share/video/'+i+'/'
tests=[
    ('1.5 复制打开抖音【演示】'+short+' 12/18 J@r.123',short),
    ('测试 https://v.douyin.com/W3a-p_mz/?share=ignored，测试','https://v.douyin.com/W3a-p_mz/'),
    ('https://www.douyin.com/video/'+i+'?mode=x',canonical),
    ('http://www.douyin.com/video/'+i,canonical),
    ('https://www.douyin.com/jingxuan?modal_id='+i,canonical),
    (canonical,canonical), ('', ''),('1. 没有链接',''),('https://test.com/',''),
    ('https://www.douyin.com.evil.com/video/'+i,''),
    ('https://www.douyin.com/note/'+i,''),
    ('https://www.douyin.com/user/abc',''),(short+' '+canonical,short)]
for txt,out in tests:assert link(txt)==out,(link(txt),out)
print('PASS: URL cases',len(tests))
for file in ['page','page2','pageShort','pageNote']:
    ids=re.findall(vid,Path(f'work/{file}.html').read_text(encoding='utf8'))
    assert len(ids)==int(file!='pageNote'),(file,ids)
    print('PASS:',file,ids)
    if '--check' in sys.argv and file in ('page','pageShort'):
        import probe
        movie=re.search('movie = downloadURL\\("([^"]+)"',s).group(1).replace('{vid}',ids[0])
        probe.check('movie',movie,'GET',probe.default,True)
