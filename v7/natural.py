"""Final vegetation, architecture and materials. Shared tree meshes preserve editable placement."""
from pathlib import Path
random.seed(12838)
textures=Path(ROOT)/'materials'
def load_image(rel,linear=False):
 im=bpy.data.images.load(str(textures/rel),check_existing=True)
 if linear:im.colorspace_settings.name='Non-Color'
 return im
def photo(name,idx):
 m=material(name,(.065,.119,.031) if idx<6 else (.27,.32,.046))
 nt=m.node_tree;bs=nt.nodes.get('Principled BSDF');t=nt.nodes.new('ShaderNodeTexImage');t.image=load_image(f'spray{idx%6}.png')
 nt.links.new(t.outputs['Color'],bs.inputs['Base Color']);nt.links.new(t.outputs['Alpha'],bs.inputs['Alpha']);m.surface_render_method='DITHERED'
 return m
for i in range(10):
 key='spray%d'%i;M[key]=photo('Bough %d'%i,i)
def spray(b,root,tip,width,idx,twist):
 p,q=Vector(root),Vector(tip)
 t=(q-p).normalized();u=t.cross(Vector((0,0,1)))
 if u.length<.02:u=t.cross(Vector((1,0,0)))
 u.normalize();u=(u*cos(twist)+t.cross(u)*sin(twist))*width*.5
 b.faces([p-u,p+u,q+u,q-u],[(0,1,2,3)],'spray%d'%idx)
def plant(b):
 me=prototype(b)
 uv=me.uv_layers.new(name='Spray UV')
 for face in me.polygons:
  if me.materials[face.material_index].name.startswith('Bough'):
   for loop,t in zip(face.loop_indices,[(0,0),(1,0),(1,1),(0,1)]):uv.data[loop].uv=t
  else:face.use_smooth=True
 return me
def botanical(i,near):
 b=Mesh(('校園庭園樹' if near else '楊梅林木')+' %02d'%i)
 shape=R(.78,1.18);base=Vector((0,0,-.15));top=Vector((R(-.35,.35),R(-.32,.32),3.35))
 fork=base.lerp(top,.54)+Vector((R(-.12,.12),R(-.09,.09),0))
 cylinder(b,base,fork,.21,'trunk',9,.147);cylinder(b,fork,top,.164,'trunk',8,.081)
 if near:
  for a in range(6):cylinder(b,(0,0,.48),(.48*cos(a),.48*sin(a),.01),.09,'trunk',6,.038)
  for j in range(29):
   a=j*2.4;z=R(.17,2.7)
   cylinder(b,(.142*cos(a),.142*sin(a),z),(.13*cos(a),.13*sin(a),z+.18),.013,'trunk',4,.009)
 for j in range(14 if near else 11):
  a=j*2.39996+R(-.33,.33)
  r=(R(1.64,3.0) if j<9 else R(.23,1.61))*shape
  h=R(3.65,5.17)+(j>=9)*1.48
  limb=Vector((r*cos(a),r*sin(a),h))
  parent=fork.lerp(top,R(-.13,.9));elbow=parent.lerp(limb,.55)+Vector((R(-.3,.3),R(-.3,.3),R(-.31,.11)))
  cylinder(b,parent,elbow,.096,'trunk',7,.052);cylinder(b,elbow,limb,.061,'trunk',6,.028)
  for s in range(9 if near else 5):
   az=s*2.4+a;t=R(.47,1.52);dist=R(.44,1.24)
   d=Vector((cos(az)*sin(t),sin(az)*sin(t),cos(t)))
   twig=limb+d*dist
   if near:cylinder(b,limb,twig,.032,'trunk',5,.008)
   length=R(.97,1.5) if near else R(1.64,2.44)
   for leaf in range(13 if near else 7):
    a2=leaf*2.39996+az
    vector=(d*.61+Vector((cos(a2),sin(a2),R(-1.06,1.13)))).normalized()
    v=twig-vector*length*.28
    idx=random.randrange(4)
    if i%3==0 and random.random()<.51:idx=4
    if i%3==1 and random.random()<.24:idx=5
    spray(b,v,v+vector*length*R(.87,1.15),length*R(.74,1.2),idx,R(-1.4,1.4))
 return plant(b)
nearTrees=[botanical(i,True) for i in range(7)]
farTrees=[botanical(i,False) for i in range(9)]
def bush(gold=False,flowers=False):
 b=Mesh('金露花' if gold else '花灌木' if flowers else '修剪樹叢')
 for j in range(100):
  az=j*2.39996;t=R(.05,1.87)
  v=Vector((cos(az)*sin(t),sin(az)*sin(t),cos(t)))
  origin=Vector((0,0,.35));pt=origin+v*R(.48,.68)
  spray(b,origin+v*.045,pt,R(.32,.58),random.randrange(4)+(6 if gold else 0),R(-1.47,1.47))
  if j%6==0:cylinder(b,(0,0,0),origin+v*.28,.014,'trunk',4,.004)
  if flowers and j%3==0:
   for k in range(5):
    q=pt+Vector((R(-.061,.061),R(-.064,.064),R(-.049,.055)))
    for a in [0,2.1,4.2]:
     l=Vector((.041*cos(a),.041*sin(a),.034))
     w=Vector((.018*sin(a),-.018*cos(a),R(-.016,.016)))
     b.faces([q,q+l*.64+w,q+l,q+l*.64-w],[(0,1,2,3)],random.choice(['leaf flower','flower']))
 return plant(b)
hedges=[bush(),bush(False,True),bush(True)]
# Replace folded proxy leaves including hidden coarse prototypes. Keep matched footprints.
for ob in list(bpy.data.objects):
 x,y,z=ob.location
 if ob.name.startswith(('樟樹林冠','Landscape tree','庭園樹','前庭修剪喬木')):
  close=(-63<x<104 and -124<y<125)
  ob.data=random.choice(nearTrees if close else farTrees)
  ob.scale.z*=R(.90,1.22)
  if ob.name.startswith('前庭修剪喬木'):ob.scale.z*=.77
  if -25<x<-18 and 99<y<109:ob.location.x+=4
  if -6<x<18 and -29<y<-14:ob.scale.z*=1.26
 elif ob.name.startswith('花圃｜'):ob.data=hedges[1]
 elif ob.name.startswith(('孔子像｜金露','月牙綠籬｜','修剪綠籬','風雨走廊紫','近景草葉','Primary island planting')):
  bpy.data.objects.remove(ob,do_unlink=True)
for j in range(59):
 a=-.54+j*.0689;r=.63+1.17*sin(pi*j/59)
 for k in range(4):
  s=R(.83,1.15)
  instance(hedges[2],25.3+8.9*cos(a)+R(-.55,.55)*r,-74.2+5.3*sin(a)+R(-.53,.53)*r,.145,(s*r,s*r,r*R(1.05,1.32)))
for x,y,count,dx,dy in [(15.4,-48.21,15,.67,0),(34,-48.24,16,.67,0),(13.8,-46,18,0,.79),(-4,-18.2,26,.64,0),(-20,-54,12,.53,0),(-42.3,111.2,8,.6,0),(-3.9,-30.4,9,0,.79),(14,-24,9,0,.66)]:
 for j in range(count):
  instance(hedges[int(y==-18.2 or x==14)],x+dx*j,y+dy*j,.035,(1.12,1.12,R(.81,1.07)))
# Add denser naturally shaded edge cover under tree rows. Keep athletics clear.
for j in range(490):
 x=R(19,195);y=R(-88,171);u,v=local(x,y)
 if u>40 and v>-49 and y>-49 and x>48:instance(random.choice(farTrees),x,y,0,(R(.48,1.27),R(.7,1.4),R(.33,.95)))
for j in range(60):
 u=R(33.4,38);v=R(-39,81);x,y,_=sport(u,v);instance(random.choice(hedges[:2]),x,y,0,(R(2,4),2,R(1.34,3.2)))
# Soft grasses along the pool coping and front lawn, avoiding pavement
for j in range(3):
 b=Mesh('剪草邊緣 %d'%j)
 for k in range(230):
  x,y=R(-.29,.29),R(-.29,.29);z=R(.012,.053);a=R(0,tau)
  b.faces([(x-.008,y,.0),(x+.008,y,.0),(x+z*.44*cos(a),y+z*.44*sin(a),z)],[(0,1,2)],'leaf%d'%random.randrange(5))
 me=prototype(b)
 for k in range(295):
  a=R(0,tau);r=R(3.45,7.82);x=4.762+r*cos(a);y=-26.43+r*sin(a)
  if y<-24.33:instance(me,x,y,.005,(1,1,R(.74,1.09)))
# Technical details on the older school windows
b=Mesh('窗戶｜分窗氣窗、窗臺、紗網壓條、空調風扇')
for j in (1,3,10,12):
 x=29.8+(j-6.5)*1.9
 for a in range(24):
  t=a*tau/24;u=(a+1)*tau/24
  cylinder(b,(x+.198*cos(t),-46.741,3.79+.198*sin(t)),(x+.198*cos(u),-46.741,3.79+.198*sin(u)),.012,'metal zinc',5)
 cylinder(b,(x,-46.73,3.79),(x,-46.754,3.79),.069,'frame',12)
 for a in range(8):
  t=a*tau/8;cylinder(b,(x,-46.758,3.79),(x+.198*cos(t),-46.758,3.79+.198*sin(t)),.005,'metal',5)
for x,y,w,k in [(-11.7,-13.65,68.8,4),(-13.1,23.7,53,4),(-10.7,-47,12.5,2)]:
 n=max(2,round(w/4.25));dx=w/n
 for i in range(n):
  xx=x-w/2+dx*(i+.5)
  for floor in range(k):
   z=3.35*floor
   b.box(xx,y-.125,z+2.375,dx-.29,.115,.04,'metal zinc')
   b.box(xx,y-.189,z+.865,dx-.134,.22,.041,'metal')
   for side in (-1,1):
    b.box(xx+side*.068,y-.056,z+1.78,.033,.103,1.38,'frame')
    b.box(xx+side*.095,y-.168,z+1.66,.024,.052,.15,'metal zinc')
   if (floor+i*3)%7==3 and floor>0:acunit(b,xx+dx*.28,y-.52,z+.471,.91)
group(b)
# Add scan-based Blender materials while keeping the built geometry, node tiles and text.
def scanned(key,source,metres,amount):
 mat=M[key];nt=mat.node_tree;bs=nt.nodes.get('Principled BSDF')
 geo=nt.nodes.new('ShaderNodeNewGeometry');sc=nt.nodes.new('ShaderNodeVectorMath');sc.operation='SCALE';sc.inputs['Scale'].default_value=1/metres
 nt.links.new(geo.outputs['Position'],sc.inputs[0])
 def tex(suffix):
  tx=nt.nodes.new('ShaderNodeTexImage');tx.image=load_image(source+'_'+suffix+'.jpg',not suffix.startswith('diff'))
  tx.projection='BOX';tx.projection_blend=.18;nt.links.new(sc.outputs[0],tx.inputs[0]);return tx.outputs[0]
 base=bs.inputs['Base Color'];mix=nt.nodes.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=amount
 if base.is_linked:nt.links.new(base.links[0].from_socket,mix.inputs[1])
 else:mix.inputs[1].default_value=base.default_value
 nt.links.new(tex('diff_2k'),mix.inputs[2]);nt.links.new(mix.outputs[0],base)
 nt.links.new(tex('rough_1k'),bs.inputs['Roughness'])
 bump=nt.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.32;bump.inputs['Distance'].default_value=.014
 if bs.inputs['Normal'].is_linked:nt.links.new(bs.inputs['Normal'].links[0].from_socket,bump.inputs['Normal'])
 nt.links.new(mix.inputs[2].links[0].from_socket,bump.inputs['Height']);nt.links.new(bump.outputs[0],bs.inputs['Normal'])
for args in [('grass','leafy_grass',4,.49),('field','grass_ground',5,.38),('asphalt','asphalt_02',6,.55),('paving','aerial_asphalt_01',14,.72),('bank','concrete_wall_007',3,.56),('white','white_plaster_02',2.6,.17),('roof','concrete_wall_007',5,.22),('trunk','japanese_camphor_bark',2,.8),('primarybrick','white_plaster_02',2,.16)]:scanned(*args)
nt=scene.world.node_tree;env=nt.nodes.new('ShaderNodeTexEnvironment');env.image=load_image('kloofendal_48d_partly_cloudy_puresky_4k.hdr')
nt.links.new(env.outputs[0],nt.nodes['Background'].inputs[0]);nt.nodes['Background'].inputs[1].default_value=.55
sun.data.angle=math.radians(4.6);sun.data.energy=1.56;scene.view_settings.exposure=.1
for im in bpy.data.images:
 if im.source=='FILE' and im.filepath:im.pack()
# Site furniture, facade service runs and more varied neighbourhood silhouettes
for ob in list(bpy.data.objects):
 if ob.name.startswith('水池景石'):
  for v in ob.data.vertices:
   v.co*=R(.88,1.12)
   v.co.x+=.19*v.co.z
  ob.modifiers.new('風化面','SUBSURF').render_levels=2
  ob.modifiers[-1].levels=2
b=Mesh('德賢樓入口舖面與凱旋樓門楣')
b.box(29.8,-49.68,.076,7.04,3.21,.102,'concrete')
gx,gy,gw,gd,_=SITE['gym'];front=gx-gw/2
for z in [.31,2.61,3.79]:b.box(front-.227,gy,z,.13,gd-10.8,.073,'frame')
for j in range(10):
 y=gy+(gd-9)*((j+.5)/10-.5)
 b.box(front-.197,y,1.52,.09,.05,2.23,'frame')
 if j in (2,4,6,8):
  for s in [-1,1]:
   b.box(front-.276,y+.16*s,1.49,.064,.04,.53,'metal')
for j in range(6):
 x=gx+(j-2.5)*3.39;y=gy-gd/2
 b.box(x,y-.05,5.73,2.36,.13,1.86,'frame')
 for l in range(12):b.box(x,y-.155,4.9+l*.151,2.31,.205,.052,'metal zinc')
 b.box(x,y-.15,4.71,2.66,.33,.145,'concrete')
for x in (gx-gw/2+.35,gx+gw/2-.35):
 cylinder(b,(x,y-.14,.1),(x,y-.14,10.42),.095,'metal',10)
 for z in [1,3.4,6.6,9.7]:cylinder(b,(x,y-.14,z),(x,y-.14,z+.063),.109,'frame',12)
group(b)
# Water tanks, rooftop utility boxes, balcony rails, overhangs, street trees
for i,(color,hue) in enumerate([((.21,.19,.18),'clay'),((.18,.214,.236),'tin'),((.436,.149,.08),'red'),((.098,.161,.207),'steel')]):
 M[hue]=material('roof '+hue,color,.63)
for j,me in enumerate(houses):
 h=max(v.co.z for v in me.vertices)-2.55
 b=Mesh('鄰里附屬設施 %d'%j)
 for s in (-1,1):
  for k in range(3):
   z=(k+.49)*h/3
   for t in range(-5,6):
    b.box(t*.58,s*6.84,z,.04,.04,.52,'frame')
   b.box(0,s*6.84,z+.26,6.78,.058,.064,'frame')
   if (j+k)%2: b.box(0,s*6.59,z+h*.165,7,1.44,.115,'metal zinc')
 b.box(2.65,1.72,h+.67,2.3,2.54,2.26,'concrete')
 cylinder(b,(2.65,1.72,h+1.8),(2.65,1.72,h+3.3),.796,'metal',16)
 for z in [1.94,2.38,2.85,3.26]:cylinder(b,(2.65,1.72,h+z),(2.65,1.72,h+z+.062),.82,'metal zinc',16)
 addons=prototype(b)
 variants=[]
 for hue in ['clay','tin','red','steel']:
  new=me.copy()
  for idx,mat in enumerate(me.materials):
   if mat==M['roof']:new.materials[idx]=M[hue]
  variants.append(new)
 for o in list(bpy.data.objects):
  if o.data!=me:continue
  x,y,z=o.location
  o.scale.x*=R(.84,1.07);o.scale.z*=R(.71,1.29)
  if random.random()<.57:o.data=random.choice(variants)
  instance(addons,x,y,z,tuple(o.scale),o.rotation_euler.z)
  for k in range(3):
   s=R(.52,1.27);u=R(-5,5);v=random.choice([-8.32,8.32]);a=o.rotation_euler.z
   instance(random.choice(farTrees),x+u*cos(a)-v*sin(a),y+u*sin(a)+v*cos(a),0,(s,s,R(.52,1.14)))
# Generic vehicles in the marked eastern bays
a=Vector(xy(1453,643));c=Vector(xy(1660,535));t=(c-a).normalized();normal=Vector((t.y,-t.x))
for j in range(int((c-a).length/2.6)):
 if random.random()<.45:continue
 p=a+t*(j+.5)*2.6+normal*4.35
 parked_car('東側停車格',*p,math.atan2(t.y,t.x),random.choice(['carwhite','cardark','metal zinc']))
# Keep the near plane and sightline out of the tree canopy on the primary school pass.
for o in list(bpy.data.objects):
 if o.type!='MESH' or o.data not in nearTrees+farTrees:continue
 x,y,z=o.location
 if -54<x<-21 and 91<y<111:
  o.location.y=87.5+R(-1,1) if x<-42 else 89+R(-1,1)
# Roadside forest belt west of campus
for j in range(145):
 x=R(-141,-104);y=R(6,156)
 if x>-113 and y>99:continue
 s=R(.82,1.69)
 instance(random.choice(farTrees),x,y,0,(s,s,R(.79,1.76)))
for o in bpy.data.objects:
 if o.name.startswith('楊梅｜林地與遠山'):
  sub=o.modifiers.new('遠山曲面','SUBSURF');sub.levels=2;sub.render_levels=2
