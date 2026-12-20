"""Run the archived checks with synthetic pages in a temporary directory."""
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

root = Path(__file__).resolve().parent
for line in (root/'SHA256SUMS').read_text(encoding='utf8').splitlines():
    digest, name = line.split('  ',1)
    if hashlib.sha256((root/name).read_bytes()).hexdigest() != digest:
        raise SystemExit('Checksum mismatch: '+name)
print('Verified installer, QR and unsigned build checksums.', flush=True)

with tempfile.TemporaryDirectory() as folder:
    dest = Path(folder)/'work'
    dest.mkdir()
    for pattern in ['*.py','*.cherri','*_unsigned.shortcut']:
        for f in (root/'work').glob(pattern):
            shutil.copyfile(f,dest/f.name)
    def page(name, item):
        (dest/(name+'.html')).write_text(
            '<script>window._ROUTER_DATA = '+json.dumps(item,separators=(',',':'))+'</script>',encoding='utf8')
    for name in ('page','page2','pageShort'):
        page(name,{'play_addr':{'uri':'videoexample1234','url_list':['https://www.iesdouyin.com/aweme/v1/play/?video_id=videoexample1234']}})
    page('pageNote',{'images':[]})
    rows=[{'uri':str(i),'url_list':[f'https://demo.douyinpic.com/{i}.webp'],
           'download_url_list':[f'https://demo.douyinpic.com/{i}-water.webp']} for i in range(15)]
    for name,n in [('albumcheck',15),('pair',2),('livepage',1)]:
        page(name,{'images':rows[:n],'group_id_str':'demo'})
    (dest/'slidesalbumcheck.json').write_text(json.dumps({'aweme_details':[{'images':rows}]}),encoding='utf8')
    for test in ('test','v2test','v3test','test4','test5'):
        subprocess.run([sys.executable,'-X','utf8',str(dest/(test+'.py'))],cwd=folder,check=True)
print('All offline tests passed.')
