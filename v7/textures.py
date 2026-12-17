"""Pack CC0 texture channels for the offline renderer. Leaf cards use a botanical branching hierarchy."""
import numpy as np, random, math, json,hashlib
from PIL import Image,ImageDraw
from pathlib import Path
from math import cos,sin,pi
random.seed(158)
D=Path('materials');W=Path('work');W.mkdir(exist_ok=True)
files=json.loads((D/'index.json').read_text())
def asset(name,key):
 m=next(a for a in files if a['asset']==name and a['key']==key)
 p=Path(m['file']);assert hashlib.md5(p.read_bytes()).hexdigest()==m['md5']
 return p
def tex(n,key):
 return Image.open(asset(n,key))
def hdr(p):
 with open(p,'rb') as f:
  while not (line:=f.readline()).startswith(b'-Y '):assert line
  _,h,_,w=line.split();w,h=int(w),int(h)
  pixels=np.empty((h,4,w),np.uint8)
  for row in pixels:
   assert f.read(4)==bytes([2,2,w>>8,w&255])
   for ch in row:
    i=0
    while i<w:
     n=f.read(1)[0]
     if n>128:n-=128;ch[i:i+n]=f.read(1)[0]
     else:ch[i:i+n]=np.frombuffer(f.read(n),'u1')
     i+=n
 rgb=np.ldexp(pixels[:,:3].astype('f'),pixels[:,3:4].astype(int)-136).transpose(0,2,1)
 rgb=rgb[:h//2]
 peak=np.unravel_index(np.argmax(rgb[:,:,1]),rgb.shape[:2])
 print('HDR sky XY',peak,'p50/p80/p99',np.percentile(rgb[:,:,1],[50,80,99]),'median horizontal',np.median(rgb[-40:],axis=(0,1)))
 rgb=rgb/np.percentile(rgb[:,:,1],65)
 np.ascontiguousarray(np.dstack([np.minimum(rgb,25),np.ones(rgb.shape[:2])]),dtype='<f2').tofile(W/'sky.bin')
 return peak
R=random.uniform
def leaf_mesh():
 color=tex('island_tree_01','leaves_diff').convert('RGBA')
 color.putalpha(tex('island_tree_01','leaves_alpha').convert('L'))
 return [color.crop((l,0,r,480)) for l,r in [(0,169),(174,351),(355,525),(526,695),(696,879)]]
leaves=leaf_mesh()
def spray(seed):
 # Coordinates use a 1 m square, origin at the root of each bough.
 im=Image.new('RGBA',(1024,1024))
 def pt(x,y):return round(x*1024),round(y*1024)
 def leaf(x,y,a,l):
  tile=random.choice(leaves)
  w,h=int(l*465),int(l*1024)
  tile=tile.resize((w,h)).rotate(-a*180/pi,resample=Image.Resampling.BICUBIC,expand=True)
  v=np.asarray(tile).copy();v[:,:,:3]=np.clip(v[:,:,:3]*R(.72,1.31),0,255)
  tile=Image.fromarray(v)
  u,b=pt(x+sin(a)*l*.42,y-cos(a)*l*.42)
  im.alpha_composite(tile,(u-tile.width//2,b-tile.height//2))
 def twig(x,y,az,length,level):
  steps=7 if level>0 else 6
  for j in range(steps):
   side=(-1)**j;az+=R(-.13,.13)
   u=x+sin(az)*length/steps;v=y-cos(az)*length/steps
   ImageDraw.Draw(im).line([pt(x,y),pt(u,v)],fill=(81,74,39,255),width=max(1,round((level+1)**1.5*2*(1-.65*j/steps))))
   x,y=u,v
   if level>0:
    if j>0 or level==1:twig(x,y,az+side*R(.51,1.11),length*R(.38,.59)*(1-.49*j/steps),level-1)
   else:
    leaf(x,y,az+side*R(.38,1.3),R(.064,.142)*(1.-.23*j/steps))
  if level<2:leaf(x,y,az,R(.102,.15))
 twig(.5,.96,R(-.13,.13),.73,2)
 if seed%2==0:twig(.5,.96,R(-.4,.4),.61,2)
 return im
def main():
 with open(W/'albedo.bin','wb') as a,open(W/'normal.bin','wb') as b:
  for name in ['leafy_grass','grass_ground','asphalt_02','concrete_wall_007','white_plaster_02','japanese_camphor_bark','aerial_asphalt_01']:
   t=tex(name,'Diffuse').convert('RGBA');t=t.resize((2048,2048));a.write(t.tobytes())
   g=tex(name,'nor_gl').convert('RGBA');g.putalpha(tex(name,'Rough').convert('L'));b.write(g.resize((1024,1024)).tobytes())
 with open(W/'leaves.bin','wb') as f:
  for i in range(6):
   if i<4:t=spray(i)
   else:
    tree='jacaranda_tree' if i==4 else 'tree_small_02'
    t=tex(tree,'leaves_diff').convert('RGBA');t.putalpha(tex(tree,'leaves_alpha').convert('L'))
    t=t.crop((0,0,1024,490) if i==4 else (420,20,858,706)).resize((1024,1024))
    if i==4:t=t.transpose(Image.Transpose.ROTATE_90)
   t.save(D/f'spray{i}.png',compress_level=3)
   f.write(t.convert('RGBa').tobytes())
 hdr(asset('kloofendal_48d_partly_cloudy_puresky','hdri'))
if __name__=='__main__':main()
