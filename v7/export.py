"""Export Blender's evaluated topology and rigid skinning matrices to Metal."""
import os,bpy,numpy as np,struct,sys,time,json
from pathlib import Path
os.chdir(Path(__file__).resolve().parent)
bpy.ops.wm.open_mainfile(filepath=str(Path('dahua-campus-v7.blend').resolve()))
s=bpy.context.scene;s.frame_set(1)
dg=bpy.context.evaluated_depsgraph_get()
def attr(items,key,n,dtype=np.float32):
 a=np.empty(len(items)*n,dtype=dtype);items.foreach_get(key,a);return a.reshape(-1,n)
def paint(m):
 name=m.name.removeprefix('V4 ')
 tag=0
 for i,keys in enumerate(['grass|forest','Uneven','Leaf|Canopy|hedge|Bougainvillea','glass|小學部綠色','Small square|Tall narrow','小學部米色','roof|ridge|Weathered red','paving|concrete|bank|Fine terrazzo','asphalt|court|track','solar','water','gold|metal|小學部香檳','600 mm','gate|wood','Clear courtyard','Lamp glow','curtain','trunk','Flag cloth'],1):
  if name.startswith(tuple(keys.split('|'))):tag=i;break
 if name.startswith('Bough '):tag=32+int(name.split()[1])
 if name.startswith('Anonymous'):tag=21
 if name.startswith(('Uniform','School satchel','Primary navy','Secondary pale','Primary burgundy')):tag=22
 if name.startswith('paving'):tag=23
 if name.startswith('asphalt'):tag=24
 if name.startswith('court'):tag=25
 if name.startswith('track'):tag=26
 if name.startswith('Fine terrazzo'):tag=27
 if name.startswith('Tall narrow'):tag=28
 if name=='rock':tag=29
 if name.startswith('Clear courtyard'):return 0
 rgb=np.sqrt(np.clip(m.diffuse_color[:3],0,1))*255
 return sum(int(round(c))<<(8*k) for k,c in enumerate(rgb))+(tag<<24)
stats={};draw=[];trans=[];bones=[];offset=0
def add_mesh(ob,group,f):
 global offset
 rig=ob.parent if ob.parent and ob.parent.type=='ARMATURE' else None
 oe=ob.evaluated_get(dg)
 me=ob.data if rig else oe.to_mesh()
 if not me or not len(me.polygons):return
 v=attr(me.vertices,'co',3)
 tri=attr(me.loop_triangles,'vertices',3,np.int32)
 mat=attr(me.loop_triangles,'material_index',1,np.int32).ravel()
 colors=np.array([paint(m) for m in me.materials],dtype=np.uint32)[mat]
 idx=colors!=0;tri=tri[idx];colors=colors[idx]
 if len(tri)==0:return
 b=np.zeros(len(v),np.int32)
 if rig:
  for g in ob.vertex_groups:
   bone=rig.pose.bones[g.name];bones.append((rig,bone,bone.bone.matrix_local.inverted()))
  b[:]=[len(bones)-len(ob.vertex_groups)+vert.groups[0].group+1 for vert in me.vertices]
 data=np.empty((len(tri),3,6),np.float32);data[:,:,:3]=v[tri]
 data.view(np.uint32)[:,:,3]=colors[:,None];data.view(np.int32)[:,:,4]=b[tri]
 data[:,:,5]=0
 if rig:
  normal=attr(me.vertices,'normal',3);sn=np.clip(np.rint(normal*127),-127,127).astype('i1')
  data.view('u1').reshape(len(tri),3,24)[:,:,20:23]=sn[tri]
 elif me.uv_layers.get('Spray UV'):
  uv=attr(me.uv_layers['Spray UV'].data,'uv',2)
  corners=attr(me.loop_triangles,'loops',3,np.int32)[idx]
  data.view('f2')[:,:,10:12]=uv[corners]
 data.tofile(f)
 start=len(trans)
 for o in group:
  trans.append(np.eye(4) if rig else np.array(o.matrix_world))
 pos=v.min(0);ext=v.max(0)-pos
 draw.append([offset,len(tri)*3,start,len(group),*map(float,pos+ext/2),float(np.linalg.norm(ext)/2),int(bool(rig))])
 offset+=3*len(tri)
 if not rig:oe.to_mesh_clear()
groups={}
for o in s.objects:
 if o.type not in ('MESH','CURVE'):continue
 groups.setdefault(o.data if not o.modifiers else o,[]).append(o)
with open('work/scene.bin','wb') as f:
 for group in groups.values():add_mesh(group[0],group,f)
np.array(trans,dtype='f').transpose(0,2,1).tofile('work/model.bin')
np.array(draw,dtype='f').tofile('work/draw.bin')
stats.update(objects=len(s.objects),triangles=offset//3,instanced_triangles=sum(d[1]*d[3]//3 for d in draw),bones=len(bones),batches=len(draw),instances=len(trans))
print(stats,flush=True)
Path('model.json').write_text(json.dumps(stats,indent=2))
assert len(bones)>200
if '--geometry' in sys.argv:sys.exit()
with open('work/motion.bin','wb') as f,open('work/cam.bin','wb') as cam:
 for frame in range(1,2257):
  s.frame_set(frame)
  m=np.array(s.camera.matrix_world,dtype='f').T.copy()
  m[3,3]=s.camera.data.lens;m.tofile(cam)
  transforms=[np.eye(4)]
  for arm,bone,rest in bones:
   transforms.append(arm.matrix_world @ bone.matrix @ rest)
  np.asarray(transforms,dtype='f').transpose(0,2,1).tofile(f)
  if frame%240==0:print(frame,flush=True)
