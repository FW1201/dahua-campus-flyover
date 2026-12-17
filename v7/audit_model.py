"""Read back the saved project, checking animated rigs and embedded materials."""
from pathlib import Path
import bpy, json, hashlib
root=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(root/'dahua-campus-v7.blend'))
s=bpy.context.scene
files=json.loads((root/'materials/index.json').read_text())
for f in files:
 assert hashlib.md5((root/f['file']).read_bytes()).hexdigest()==f['md5']
images=[i for i in bpy.data.images if i.source=='FILE' and i.filepath]
info={'objects':len(s.objects),'start':s.frame_start,'end':s.frame_end,'camera':s.camera.name,
 'rigs':sum(o.type=='ARMATURE' for o in s.objects),'packed':[i.name for i in images if i.packed_file],
 'unpacked':[i.name for i in images if not i.packed_file],'source_files_verified':len(files)}
assert info['rigs']==47 and info['end']==2256
print(info)
(root/'model-check.json').write_text(json.dumps(info,ensure_ascii=False,indent=2))
