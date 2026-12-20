from pathlib import Path
import sys,plistlib,base64,re
import check_signed
path=Path('work/DouyinLive5_unsigned.shortcut')
p=plistlib.loads(path.read_bytes())
assert p['WFWorkflowTypes']==['ActionExtension']
assert p['WFWorkflowInputContentItemClasses']==['WFSafariWebPageContentItem']
ls=p['WFWorkflowActions']
def param(i):return ls[i]['WFWorkflowActionParameters']
def rg(i,s):return re.findall(param(i)['WFMatchTextPattern'],s)
assert param(2)['WFInput']['Value']['Type']=='ExtensionInput'
assert param(26)['WFInput']['Value']['OutputUUID']==param(25)['UUID']
assert param(25)['WFInput']['Value']['OutputUUID']==param(10)['UUID']
assert len([l for l in ls if 'savetocameraroll' in l['WFWorkflowActionIdentifier']])==1
assert rg(3,'https://www.iesdouyin.com/aweme/v1/play/?video_id=demo0123456789&ratio=default&line=0')
assert not rg(3,'NO_VIDEO')
for n in (28,32):
    b=n.to_bytes(4,'big')+b'ftypisom'+bytes(n-12)
    assert rg(18,base64.b64encode(b).decode())
for b in [b'RIFF0000WEBP',b'\xff\xd8\xff\xdb00JFIF00',b'ID3aaaaaaaaaaaa',b'<html>no video</html>']:
    assert not rg(18,base64.b64encode(b).decode())
print('Tests passed: correct share sheet, no photo path, 2 synthetic MP4 headers, 4 invalid formats.')
if len(sys.argv)>1:
    raw=Path('outputs/DouyinLive5.shortcut').read_bytes()
    assert raw.startswith(b'AEA1')
    a,la=check_signed.import_local(path.read_bytes())
    b,lb=check_signed.import_local(raw)
    assert check_signed.canonical(a)==check_signed.canonical(b)
    print('Verified local build matches signed V5.')
