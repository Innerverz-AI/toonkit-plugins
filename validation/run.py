#!/usr/bin/env python3
"""Run release validation without live MCP/browser writes. The motion-MV suite requires ffmpeg with libvpx-vp9."""
import argparse,ast,json,os,re,subprocess,sys,time
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__);p.add_argument('--work',type=Path,required=True);p.add_argument('--plugin-root',type=Path,help='Validate an extracted plugin instead of the checkout');a=p.parse_args()
ROOT=Path(__file__).resolve().parent.parent;PLUGIN=(a.plugin_root or ROOT/'plugins/toonkit').resolve();sys.dont_write_bytecode=True

def run(argv,env=None):
    t=time.monotonic();r=subprocess.run(argv,env=env,capture_output=True,text=True)
    return {'passed':r.returncode==0,'exitCode':r.returncode,'seconds':round(time.monotonic()-t,3),'stdout':r.stdout,'stderr':r.stderr}
a.work.mkdir(parents=True,exist_ok=True);reports={}
try:
    for file in PLUGIN.rglob('*.py'):ast.parse(file.read_text())
    for file in list(PLUGIN.rglob('*.mjs'))+list(PLUGIN.rglob('*.js')):
        r=run(['node','--check',str(file)])
        if not r['passed']:raise ValueError(r['stderr'])
    for file in (PLUGIN/'skills').rglob('*.md'):
        text=re.sub(r'```.*?```|`[^`]*`','',file.read_text(),flags=re.S)
        for target in re.findall(r'\]\(([^)]+)\)',text):
            if '://' not in target and not target.startswith('#') and not (file.parent/target.split('#')[0]).exists():raise ValueError('Broken document link: '+str(file)+' -> '+target)
    skill=(PLUGIN/'skills/previz/SKILL.md').read_text()
    front=skill.split('---')[1]
    if not re.search(r'^name: previz$',front,re.M) or re.search(r'^hooks:',front,re.M):raise ValueError('previz skill frontmatter changed: expected name previz and no hooks')
    env={**os.environ,'TOONKIT_TEST_PLUGIN':str(PLUGIN)}
    reports['motion']=run(['node','--test','--test-reporter=tap',str(ROOT/'validation/tests/test_motion_mv.mjs')],env)
except Exception as e:reports['setup']={'passed':False,'message':str(e)}
passed=all(r['passed'] for r in reports.values()) and set(reports)=={'motion'}
for name,report in reports.items():(a.work/(name+'.json')).write_text(json.dumps(report,indent=2)+'\n')
summary={'passed':passed,'suites':{k:{x:v[x] for x in ('passed','exitCode','seconds','message') if x in v} for k,v in reports.items()},'python':sys.version.split()[0],'node':subprocess.check_output(['node','--version'],text=True).strip(),'liveToolsUsed':False}
(a.work/'validation-result.json').write_text(json.dumps(summary,indent=2)+'\n');print(json.dumps(summary));sys.exit(0 if passed else 1)
