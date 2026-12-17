"""Check positions in exported bone transforms against each rig's local walking plane."""
import numpy as np, json
from pathlib import Path
import os
os.chdir(Path(__file__).resolve().parent)
motion=np.fromfile('work/motion.bin','f').reshape(2256,612,4,4).transpose(0,1,3,2)
bones=motion[:,1:].reshape(2256,47,13,4,4)
assert np.isfinite(motion).all()
local=np.linalg.inv(bones[:,:,0])
stats={}
for side,x,knee,foot in [('L',-.10,3,5),('R',.10,8,10)]:
 k=(local@bones[:,:,knee])@np.array([x,-.157,.49,1.])
 f=(local@bones[:,:,foot])@np.array([x,0,.12,1.])
 stats[side]={'lateral_knee_excursion_max_m':float(abs(k[:,:,0]-x).max()),'ankle_height_interval_m':[float(f[:,:,2].min()),float(f[:,:,2].max())],'knee_forward_of_hip_ankle_midpoint_fraction':float((k[:,:,1]<f[:,:,1]*.5).mean())}
cam=np.fromfile('work/cam.bin','f').reshape(2256,4,4)
assert np.isfinite(cam).all()
stats['samples_per_side']=2256*47
stats['camera_min_translation_per_frame_m']=float(np.linalg.norm(np.diff(cam[:,3,:3],axis=0),axis=1).min())
stats['scope']='Local knee and ankle coordinates, no mesh or path contact inference'
print(stats)
Path('animation-check.json').write_text(json.dumps(stats,indent=2))
