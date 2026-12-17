"""Check the 14 camera edits and identify outliers within each shot."""
import os,json
from pathlib import Path
import subprocess
import numpy as np
os.chdir(Path(__file__).resolve().parent)
p=subprocess.Popen(['ffmpeg','-v','error','-xerror','-i','dahua-v6-4K-clean.mp4','-an','-vf','scale=224:126:flags=area','-pix_fmt','gray','-f','rawvideo','-'],stdout=subprocess.PIPE)
frames=np.frombuffer(p.stdout.read(),'u1').reshape(2256,126,224)
assert p.wait()==0
delta=np.abs(np.diff(frames.astype(np.int16),axis=0)).mean((1,2))
shots=json.loads(Path('shots.json').read_text())
rows=[]
for s in shots:
 a,b=s['start'],s['end']
 within=delta[a-1:b-1]
 row={'name':s['name'],'cut_before':round(float(delta[a-2]),3) if a>1 else None,'max_inside':round(float(within.max()),3),'max_at':int(a+within.argmax()+1),'median_inside':round(float(np.median(within)),3),'identical_adjacent_samples':int((within==0).sum())}
 rows.append(row)
cuts=sorted((np.argsort(-delta)[:14]+2).tolist())
expected=[s['start'] for s in shots[1:]]
data={'resolution':[224,126],'metric':'Adjacent frame mean absolute luma difference, 8-bit. Limited to detection of large visual discontinuities.','strongest_14_transitions':cuts,'matches_shot_list':cuts==expected,'shots':rows}
Path('continuity.json').write_text(json.dumps(data,ensure_ascii=False,indent=2))
print(data['matches_shot_list'],data['strongest_14_transitions'])
