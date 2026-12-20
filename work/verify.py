import plistlib
import pathlib
import json
import re
import sys
from collections import Counter

path=pathlib.Path(sys.argv[1])
d=plistlib.loads(path.read_bytes())
actions=d['WFWorkflowActions']
used=set()
stack=[]
expected='comment getclipboard text.match conditional alert exit nothing conditional nothing getitemfromlist text.replace text.replace downloadurl gethtmlfromrichtext text.match conditional alert exit nothing conditional nothing text.match.getgroup getitemfromlist downloadurl conditional alert exit nothing conditional nothing savetocameraroll notification'.split()
assert [act['WFWorkflowActionIdentifier'] for act in actions] == ['is.workflow.actions.'+x for x in expected]
for act in actions:
    params=act.get('WFWorkflowActionParameters',{})
    for ref in re.findall('"OutputUUID": "([^"]+)"',json.dumps(params)):
        assert ref in used,ref
    if 'UUID' in params:
        assert params['UUID'] not in used
        used.add(params['UUID'])
    if 'GroupingIdentifier' in params:
        if params['WFControlFlowMode']==0:
            stack.append(params['GroupingIdentifier'])
        elif params['WFControlFlowMode']==2:
            assert stack.pop()==params['GroupingIdentifier']
assert not stack
def par(i):return actions[i]['WFWorkflowActionParameters']
assert par(30)['WFInput']['Value']['OutputUUID']==par(23)['UUID']
assert par(23)['WFURL']['Value']['string']=='https://www.iesdouyin.com/aweme/v1/play/?video_id=\ufffc&ratio=720p&line=0'
assert par(12)['WFHTTPHeaders']['Value']['WFDictionaryFieldValueItems'][0]['WFKey']['Value']['string']=='User-Agent'
assert par(12)['WFHTTPHeaders']['Value']['WFDictionaryFieldValueItems'][0]['WFValue']['Value']['string'].startswith('Mozilla/5.0 (iPhone;')
assert par(21)['WFGroupIndex']==1
assert all(par(i)['WFCondition']==101 for i in [3,15,24])
print('Checked',len(actions),'actions, references, branches, URLs, headers and photo input.')
if len(sys.argv)>2:
    pathlib.Path(sys.argv[2]).write_bytes(plistlib.dumps(d, fmt=plistlib.FMT_BINARY,sort_keys=False))
    assert d == plistlib.loads(pathlib.Path(sys.argv[2]).read_bytes())
