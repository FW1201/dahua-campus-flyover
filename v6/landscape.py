"""v6 details in the local coordinate frame. Configured from the drone and stills."""
random.seed(7350)
from math import sin,cos,pi,tau,sqrt
R=random.uniform
for name,rgb in [('Canopy ochre',(.32,.43,.046)),('Canopy lime',(.46,.54,.062)),('Canopy shade',(.142,.238,.027)),('Canopy deep',(.027,.078,.018)),('Canopy fern',(.045,.145,.039)),('Canopy light',(.104,.237,.043)),('Canopy olive',(.17,.24,.037)),('Lamp glow',(.99,.95,.77)),('roof rose',(.58,.146,.139)),('asphalt edge',(.105,.112,.12)),('gate granite',(.065,.032,.028)),('stone',(.47,.435,.363)),('metal zinc',(.18,.20,.21)),('glass sky',(.047,.085,.105)),('wood panel',(.21,.099,.04)),('yellow paint',(.88,.56,.11)),('leaf flower',(.79,.117,.307))]:
 M[name]=material(name,rgb,.68)
def group(b,x=0,y=0,a=0,z=0):
 o=b.finish();o.location=(x,y,z);o.rotation_euler.z=a;return o
def prototype(b):
 ob=b.finish();me=ob.data;bpy.data.objects.remove(ob,do_unlink=True);return me
def instance(me,x,y,z,scale,a=None):
 o=bpy.data.objects.new(me.name,me);bpy.context.collection.objects.link(o);o.location=(x,y,z);o.scale=scale;o.rotation_euler.z=a if a!=None else R(0,tau);return o
# Individual piers and punched windows in the administration wing, per 前庭行政樓細節.
b=Mesh('德賢樓｜白磚深窗、入口雨庇、柱列')
for j in range(15):
 x=29.8+(j-7)*1.9
 b.box(x,-46,3.32,.35,.82,6.64,'white')
 b.box(x,-46.44,3.38,.275,.085,6.47,'white')
for j in range(14):
 x=29.8+(j-6.5)*1.9
 for k in range(2):
  if k==0 and 5<=j<=8:continue
  z=k*3.35
  for h0,h1 in [(0,1.04),(2.77,3.35)]:b.box(x,-46,z+(h0+h1)/2,1.91,.41,h1-h0,'white')
  b.box(x,-45.89,z+1.91,1.59,.09,1.76,'glass')
  for dx in [-.75,0,.75]:b.box(x+dx,-46.03,z+1.91,.058,.14,1.78,'frame')
  for dz in [1.06,2.33,2.75]:b.box(x,-46.06,z+dz,1.56,.13,.067,'frame')
  b.box(x,-46.15,z+1.015,1.58,.55,.066,'concrete')
  if k==1 and j in (1,3,10,12):acunit(b,x,-46.43,z+.44,1.1)
for x in (16.03,43.57):b.box(x,-46,3.34,1.0,.66,6.68,'white')
b.box(29.8,-46,6.64,29.5,1.4,.26,'white')
b.box(29.8,-46.78,3.62,9.4,3.1,.88,'white')
b.box(29.8,-46.73,3.16,9.38,3.07,.055,'frame')
b.box(29.8,-46.21,1.55,7.5,.1,3.1,'glass')
for j in range(9):
 x=26+j*.95;b.box(x,-46.31,1.66,.082,.13,3,'frame')
 if j%2:b.box(x+.12,-46.46,1.29,.032,.06,.52,'metal')
for x in (25.92,33.68):
 b.box(x,-46.74,1.68,.79,1.77,3.21,'gate')
 for j in range(7):b.box(x,-47.635,.45+.38*j,.79,.02,.013,'metal zinc')
for i in range(3):b.box(29.8,-48.11+.34*i,.098+i*.067,7.07,1.6,.13,'stone')
group(b);label('德 賢 樓',(29.8,-48.35,3.32),.84)
# Barrel-vault sports hall as seen in aerial stills. Keep v5 solar arrays, follow shell.
b=Mesh('凱旋樓｜弧形金屬屋面、山牆封板與架高光電板')
def archZ(u):return 12.35-1.75*(u/12)**2
for i in range(48):
 a=-12+i*.5;c=a+.5
 b.faces([(a,-15.75,archZ(a)),(c,-15.75,archZ(c)),(c,15.75,archZ(c)),(a,15.75,archZ(a))],[(0,1,2,3)],'roof rose')
 cylinder(b,(a,-15.75,archZ(a)),(a,15.75,archZ(a)),.026,'ridge',6)
 for side in (-1,1):
  b.faces([(a,side*15,10.47),(a,side*15,archZ(a)),(c,side*15,archZ(c)),(c,side*15,10.47)],[(0,1,2,3)],'white')
  cylinder(b,(a,side*15.75,archZ(a)),(c,side*15.75,archZ(c)),.11,'white',8)
for side in (-1,1):
 b.box(side*11.94,0,10.52,.25,31.6,.28,'white')
 for j in range(7):
  for k in range(4):
   u=side*(2+1.95*k);v=(j-3)*2.69
   b.faces([(xx,yy,archZ(xx)+.18) for xx,yy in [(u-.91,v-1.27),(u+.91,v-1.27),(u+.91,v+1.27),(u-.91,v+1.27)]],[(0,1,2,3)],'solar')
   for xx in (u-.91,u+.91):cylinder(b,(xx,v-1.27,archZ(xx)+.18),(xx,v+1.27,archZ(xx)+.18),.026,'metal',5)
   for yy in (v-1.27,v+1.27):cylinder(b,(u-.91,yy,archZ(u-.91)+.18),(u+.91,yy,archZ(u+.91)+.18),.024,'metal',5)
 for j in range(8):
  xx=(j-3.5)*2.52;b.box(xx,side*15.1,8.5,2.03,.15,1.72,'curtain')
  for dx in (-1,0,1):b.box(xx+dx,side*15.2,8.5,.068,.085,1.77,'frame')
for j in range(10):
 y=(j-4.5)*2.02
 b.box(-11.48,y,3.33,.1,2,.085,'metal zinc')
 for z in (.43,3.92):b.box(-11.43,y,z,.13,2,.11,'frame')
 b.box(-11.78,y,4.0,.39,.32,.048,'Lamp glow')
for j in range(3):b.box(-13.3-j*.27,0,.16-j*.034,.35,21,.095,'stone')
group(b,73.8,-82.1)
# Street frontage in entrance local coordinates
b=Mesh('校門｜花崗石接縫、警衛室、雨棚與側門')
for side in (-1,1):
 for j in range(8):b.box(side*5.5,-.507,.45+j*.492,1.01,.018,.012,'metal zinc')
 for dx in (-.41,.41):b.box(side*5.5+dx,-.51,2.25,.022,.025,4.24,'metal')
b.box(0,0,4.96,13.28,1.34,.12,'gate granite')
for z in (3.52,4.17,4.91):b.box(0,-.595,z,11.52,.049,.047,'metal zinc')
b.box(9.36,1.05,1.62,5.95,4.24,3.23,'white')
b.box(9.14,.58,3.28,7.55,6.01,.35,'stone')
for j in range(4):b.box(9.14,-2.44,3.14+.085*j,7.56,.049,.029,'metal')
b.box(9.42,-1.14,1.84,4.96,.14,1.67,'glass')
b.box(6.32,.76,1.84,.16,3.26,1.67,'glass')
for i in range(6):b.box(6.97+.98*i,-1.25,1.84,.06,.08,1.7,'frame')
for j in (1,2.33,2.67):
 b.box(9.42,-1.26,j,5.11,.09,.07,'frame');b.box(6.21,.76,j,.08,3.36,.07,'frame')
for i in range(4):b.box(6.21,-.88+i*1.09,1.84,.09,.067,1.7,'frame')
b.box(9.4,-1.23,.94,5.24,.55,.1,'concrete')
for j in range(4):b.box(6.15,-1.12,.35+j*.2,.2,.22,.21,'yellow paint' if j%2 else 'seal')
for side in (-1,1):
 for j in range(8):
  x=side*(8+3.1*j+(7 if side==1 else 0))
  b.box(x,0,.41,3.1,.29,.8,'stone');b.box(x,0,.86,3.1,.38,.13,'white')
  b.box(x-1.45,0,1.1,.3,.38,2.2,'white')
  for k in range(14):b.box(x-1.26+.2*k,0,1.46,.043,.042,1.13,'frame')
  b.box(x,0,1.96,3.1,.086,.081,'frame')
group(b,12,-99,math.radians(-40))
# More continuous circulation under the existing forecourt and between the wings.
polygon('前庭車道補面',[(-21,-54),(52,-49),(62,-69),(60,-101),(23,-107),(6,-104),(-23,-68)],.068,'asphalt')
ribbon('西側通學步道',[(-19,-66),(-28,-50),(-50,-17),(-51,34),(-34,58),(-33,76),(-29,98),(-34,115)],5.8,.084,'paving')
ribbon('後側校道',[(-98,102),(-69,101),(-37,103),(-21,109),(-4,108),(19,104),(23,91),(22,71),(11,47),(-26,48),(-44,49)],5,.082,'asphalt')
ribbon('教學區連絡道',[(-53,-20),(-22,-20),(0,-17),(23,-19),(26,-10),(18,19),(13,39),(10,47)],3.6,.082,'paving')
ribbon('入口車道',[(5,-107),(12,-99),(17,-93),(6,-90),(-7,-77),(-18,-64)],10,.083,'paving')
ribbon('體育館迴車道',[(18,-105),(52,-105),(85,-103),(97,-95)],7,.09,'asphalt')
b=Mesh('通學過街線與路緣')
for i in range(10):obox(b,5.79+.528*i,-106.4+.628*i,.124,4,.39,.018,math.radians(-40),'line')
for a,c in zip(road,road[1:]):
 v=Vector(c)-Vector(a);n=Vector((-v.y,v.x)).normalized()
 for side in (-1,1):
  for dist,w,m in [(4.2,.09,'line'),(4.68,.29,'concrete'),(5.58,1.51,'paving')]:
   pt=(Vector(c)+Vector(a))*.5+n*side*dist;obox(b,*pt,.083,v.length+.3,w,.036,math.atan2(v.y,v.x),m)
group(b)
# Forecourt and courtyard planting. Dense, irregular layered crown clusters with tips.
def tuft(b,p,r,choices,n=7,leaves=16):
 x,y,z=p;rx,ry,rz=r;verts=[(x,y,z-rz),(x,y,z+rz)]
 for layer in (-.45,.38):
  for i in range(n):
   a=tau*i/n+layer*.34;v=R(.7,1.18)
   verts.append((x+rx*cos(a)*v,y+ry*sin(a)*v,z+rz*(layer+R(-.19,.19))))
 for i in range(n):
  a=2+i;c=2+(i+1)%n
  for face in ((0,c,a),(a,c,c+n,a+n),(a+n,c+n,1)):
   b.faces([verts[t] for t in face],[tuple(range(len(face)))],random.choice(choices))
 for _ in range(leaves):
  a=R(0,tau);h=R(-.75,1);v=sqrt(1-h*h);q=Vector((x+rx*v*cos(a),y+ry*v*sin(a),z+rz*h));d=Vector((rx*R(.15,.38)*cos(a),ry*R(.15,.38)*sin(a),rz*R(-.23,.34)));e=Vector((-rx*.153*sin(a),ry*.153*cos(a),rz*R(-.21,.23)))
  b.faces([q-d,q+e,q+d,q-e],[(0,1,2,3)],random.choice(choices))
greens=['Canopy deep','Canopy fern','Canopy light','Canopy olive']
def crown(t):
 b=Mesh('樟樹林冠 %02d'%t);cylinder(b,(0,0,-.16),(.15,0,4.45),.225,'trunk',7,.075)
 for j in range(12):
  a=j*2.4+t;rr=R(1.37,2.93) if j<9 else R(.2,1.34)
  x=rr*cos(a);y=rr*sin(a);z=R(4.16,6.23)+(j>=9)*1.58
  cylinder(b,(.11,0,R(1.6,3.6)),(x,y,z),.084,'trunk',5,.018)
  tuft(b,(x,y,z),(R(1.3,2.07),R(1.3,2.07),R(1.17,1.85)),[greens[t%3],greens[t%3],greens[t%3+1]],6,19)
 return prototype(b)
crowns=[crown(i) for i in range(6)]
def canopy(x,y,sz=1,h=1):
 if -26<x<-4 and -76<y<-54:return
 instance(random.choice(crowns),x,y,0,(sz,sz,sz*h))
# Crescent opens towards the gate and frames the statue without hiding it
b=Mesh('孔子像｜金露花弧形綠籬')
for j in range(54):
 a=-.54+j*.076
 x=25.3+8.9*cos(a);y=-74.2+5.3*sin(a);r=.72+1.08*sin(pi*j/54)
 for k in range(3):
  tuft(b,(x+R(-.51,.51),y+R(-.43,.43),.46+r*.44),(r*.82,r*.68,r*.61),['Canopy lime','Canopy ochre','Canopy shade'],8,50)
group(b)
b=Mesh('花圃｜枝葉與九重葛')
for j in range(8):
 a=j*2.4;tuft(b,(.36*cos(a),.32*sin(a),.45+R(-.08,.13)),(.41,.39,.41),greens[1:],7,33)
for j in range(14):
 a=j*2.4;tuft(b,(.54*cos(a),.52*sin(a),R(.65,.91)),(.09,.1,.084),['leaf flower','flower'],4,3)
blooms=prototype(b)
for x,y,count,dx,dy in [(-4,-18,17,1,0),(11,-30,9,.1,1),(-1,-30,10,-.1,1),(16,-49,10,1,0),(34,-49,10,1,0),(-3.6,-41,18,1,0),(-21,-55,8,1,0),(-57,118,13,1,0),(-26,118,9,1,0)]:
 for j in range(count):
  h=R(.66,1.05);instance(blooms,x+dx*j,y+dy*j,.05,(h,h,h))
for i in range(18):instance(blooms,-3+i,-41,2.68,(1.1,1.6,.72))
for x,y,k in [(-3,-21,1.2),(13,-23,1.21),(9,-17,.89),(-22,-49,1.23),(-20,-32,1.39),(-32,-16,1.1),(47,-46,1.2),(44,-55,.8),(55,-63,.85),(55,-100,1.24),(14,-47,.76),(-37,16,1.24),(-30,21,1.13),(9,17,1.64),(17,7,1.54),(10,39,1.24),(-18,42,1.4),(-43,40,1.3),(-47,63,1.6),(-29,71,.91),(25,101,.89),(-68,116,1.48),(-8,113,1.35),(-21,105,1.2),(-55,107,1.04),(-73,97,1.4)]:canopy(x,y,k)
# Flanking street trees, clear driveways
for a,c in zip(road,road[1:]):
 v=Vector(c)-Vector(a);n=Vector((-v.y,v.x)).normalized()
 for j in range(int(v.length/7)):
  p=Vector(a)+v.normalized()*(j*7+3)+n*7.1
  if -25<p.x<5 and p.y<-48 or (p-Vector((12,-99))).length<26 or p.y>61 or p.x>40:continue
  canopy(*p,R(.83,1.14),1.32)
# Eastern forest and rear shelterbelt
for _ in range(2550):
 x=R(-240,336);y=R(-170,345);u,v=local(x,y)
 if x<-108 or y>161 or (u>38 and v>-53 and y>-97 and x>30) or (y>91 and x>32 and v>93) or (x>120 and y<-53):
  if -143<x<-100 and -12<y<132:continue
  if x<135 and y<-47 and x>87:continue
  canopy(x,y,R(.94,2.24),R(.81,1.23))
for j in range(82):
 x=R(-85,-28);y=R(-32,62)
 if x<-51 and x> -62-.38*y or -47<x<-39 and y>0:canopy(x,y,R(.9,1.6))
for j in range(29):
 x,y,z=sport(37+R(-1,2),-49+j*4.9);canopy(x,y,R(.99,1.55))
# Neighbourhood model derived from the residential rows in the film, no exact parcels claimed
for j in range(4):
 b=Mesh('鄰里｜斜屋頂住宅 %02d'%j)
 h=R(8,12)
 b.box(0,0,h/2,11,12,h,'stone' if j==1 else 'white')
 roof(b,0,0,11,12,h,2.55)
 for side in (-1,1):
  for k in range(3):
   for xx in (-3.6,0,3.6):
    b.box(xx,side*6.04,(k+.56)*h/3,1.88,.14,1.52,'glass')
    b.box(side*5.51,xx,(k+.56)*h/3,.12,1.67,1.32,'glass')
   b.box(0,side*6.26,(k+.23)*h/3,6.8,1.29,.21,'white')
   b.box(0,side*6.84,(k+.32)*h/3,6.8,.12,.77,'concrete')
 me=prototype(b)
 for i in range(15):
  x=-153-j*18;y=-111+i*21
  instance(me,x,y,0,(1,1,R(.92,1.1)),.02)
  canopy(x-5,y+8,1.27)
 for i in range(8):
  x=-110+i*17+j*12;y=-136-j*22-i*8
  instance(me,x,y,0,(1,1,R(.9,1.1)),-.46);canopy(x+7,y+6,1)
for j in range(4):
 ribbon('住宅巷道',[(-121+j*12,-144-j*22),(26+j*12,-213-j*22)],5.2,.088,'asphalt')
for j in range(6):
 b=Mesh('遠景街廓 %02d'%j);h=R(15,38)
 b.box(0,0,h/2,21,16,h,'concrete' if j%2 else 'stone');b.box(0,0,h+1,8,6,2,'white')
 for k in range(int(h/3.3)):
  for side in (-1,1):
   for xx in range(-8,10,3):b.box(xx,side*8.05,1.72+k*3.3,1.94,.22,1.42,'glass')
   b.box(side*10.52,0,1.72+k*3.3,.18,11,1.42,'glass')
 me=prototype(b)
 for i in range(36):
  a=R(0,tau);k=R(343,635)
  if cos(a)>.5:continue
  instance(me,k*cos(a),k*sin(a),-3,(1,1,R(.72,1.48)),round(a*2)/2)
# Rolling ground beyond campus, varied ridge line
b=Mesh('楊梅｜林地與遠山')
verts=[]
for j in range(111):
 for i in range(111):
  x=(i-55)*18;y=(j-55)*18;k=math.hypot(x,y)
  z=(-3.85 if k<135 else -.23)+min(1,max(0,(k-228)/388))*(48+18*sin(x*.021)+13*cos(y*.033)+12*sin((x+y)*.038)+R(-6,6))
  verts.append((x,y,z))
b.faces(verts,[(a,a+1,a+112,a+111) for a in range(110*111) if a%111<110],'forest');group(b)
# Athletic apron, start ticks, lane staggers, gratings and roof flashing
b=Mesh('競技場｜分道前伸線、排水蓋、看台收邊')
for j in range(6):
 r=17+j*1.065
 for a in (pi+.045+j*.18,1.64+j*.08):
  v0=22 if a<pi else -22
  obox(b,(r+.53)*cos(a),v0+(r+.53)*sin(a),-3.11,.98,.088,.012,a,'line')
 for v in (-31,17,25,38):b.box(-22.87+1.065*j,v,-3.105,.45,.083,.012,'yellow paint')
for j in range(132):b.box(-27.48,-49.5+j*.75,-3.143,.24,.719,.05,'metal zinc')
for j in range(15):b.box(-36,-10.45+j*1.5,1.53,12.9,.059,.12,'metal')
b.box(-36,0,1.502,12.85,21.86,.023,'bank')
for side in (-1,1):
 b.box(-36,side*11,1.46,13.13,.21,.38,'white')
 for j in range(3):b.box(-40.7+j*4.6,side*10.9,-.63,.12,.19,3.42,'metal')
group(b,*TC,ANGLE)
# Window return trim, entrance lighting, planter edging and corridor lighting.
b=Mesh('門窗細部｜窗臺、側框、雨庇肋材')
for key in ('south','north','service','west','front'):
 x,y,w,d,f=SITE[key]
 for side in (-1,1):
  for k in range(f):
   for i,dy in enumerate((-.21,-.05,.24)):
    if i==0 and key in ('south','north') and side==1:continue
    xx=x+side*(w/2+.228);yy=y+dy*d
    for dz in (.93,2.22,2.76):b.box(xx,yy,k*3.35+dz,.17,1.52,.064,'frame')
    for dy1 in (-.71,0,.71):b.box(xx,yy+dy1,k*3.35+1.86,.12,.062,1.84,'frame')
    b.box(xx,yy,k*3.35+.89,.32,1.63,.081,'white')
for x in range(-38,20,10):b.box(x,-2.35,2.899,1.19,.17,.025,'Lamp glow')
for x in range(-41,20,7):
 b.box(x+2.45,-3.27,1.076,2.83,.24,.073,'wood')
 for i in range(4):
  for k in range(6):b.box(x+1.7+i*.43,-3.313,1.97-k*.056,.18,.012,.013,'frame' if k else 'redletter')
for i in range(17):
 x=-4.1+i*1.21
 for side in (-1,1):cylinder(b,(x,-41,3.2),(x,-41+side*1.43,2.72),.044,'white',7)
for x in (-15.3,-10.7,-6.1):
 r=1.42 if x==-10.7 else .85
 for j in range(7):
  a=pi*j/6;cylinder(b,(x,-53.23,1.83),(x+r*cos(a),-53.23,1.83+r*sin(a)),.025,'frame',6)
 b.box(x,-53.235,1.84,r*2,.051,.082,'frame')
 b.box(x,-53.235,1,.068,.068,1.65,'frame')
group(b)
# Animated visibility keys in v5 were specific to its two isolated student shots.
for ob in bpy.data.objects:
 if ob.parent and ob.parent.type=='ARMATURE' and ob.type=='MESH':
  ob.animation_data_clear();ob.hide_render=False
# Hero trees: forked secondary branches and dense clusters of individual leaves.
def sprigs(b,x,y,z,rx,ry,rz,count,colors,s=.12):
 for j in range(count):
  a=R(0,tau);t=R(-1,1);r=sqrt(1-t*t)*R(.66,1.04)
  p=Vector((x+rx*cos(a)*r,y+ry*sin(a)*r,z+rz*t));a+=R(-1,1)
  d=Vector((s*cos(a),s*sin(a),R(-s,s)))*R(.59,1.24)
  w=Vector((-.48*s*sin(a),.48*s*cos(a),R(-s*.46,s*.46)))
  b.faces([p+d,p-w,p-d,p+w],[(0,1,2,3)],random.choice(colors))
def specimen(i):
 b=Mesh('庭園樹｜枝梢葉叢 %d'%i);cylinder(b,(0,0,-.1),(.16,0,3.28),.19,'trunk',10,.095)
 for j in range(13):
  a=j*2.4+i;r=R(1.37,2.96) if j<10 else R(.1,1.32)
  h=R(3.25,4.66)+(j>=10)*1.77
  tip=Vector((r*cos(a),r*sin(a),h));joint=tip*.54+Vector((0,0,.64))
  cylinder(b,(.1,0,R(1.19,2.38)),joint,.088,'trunk',8,.05)
  cylinder(b,joint,tip,.054,'trunk',7,.024)
  for k in range(7):
   c=tip+Vector((R(-.85,.85),R(-.84,.84),R(-.13,1.21)))
   cylinder(b,tip,c,.026,'trunk',5,.004)
   sprigs(b,*c,.71,.73,.54,110,greens[i%2:i%2+3],.147)
 return prototype(b)
near=[specimen(j) for j in range(4)]
for o in list(bpy.data.objects):
 if o.name.startswith('樟樹林冠') and -78<o.location.x<68 and -105<o.location.y<119:
  o.data=random.choice(near)
b=Mesh('月牙綠籬｜金露花葉尖')
for j in range(57):
 a=-.54+j*.0716;r=.72+1.08*sin(pi*j/57)
 sprigs(b,25.3+8.9*cos(a),-74.2+5.3*sin(a),.53+r*.44,r*1.13,r*1.01,r*.74,400,['Canopy lime','Canopy ochre','Canopy shade'],.109)
group(b)
# Hair, beard, facial planes and the layered sleeves of the statue.
b=Mesh('先師像｜冠髻、長鬚、衣領與拱手')
for dx,dy,z,rx,ry,rz in [(0,-.05,3.42,.20,.18,.22),(0,.04,3.56,.207,.179,.148),(0,.052,3.71,.1,.1,.075),(0,-.225,3.4,.038,.048,.051),(0,-.167,3.23,.148,.096,.144),(0,-.39,2.484,.14,.089,.092)]:
 ellipsoid(b,(mx+dx,my+dy,z),(rx,ry,rz),'bronze')
for side in (-1,1):
 ellipsoid(b,(mx+side*.184,my,3.4),(.043,.043,.075),'bronze')
 cylinder(b,(mx+side*.27,my-.165,2.94),(mx-side*.13,my-.305,2.54),.038,'bronze',8)
 cylinder(b,(mx+side*.125,my-.184,3.49),(mx+side*.028,my-.219,3.485),.021,'bronze',7)
 for j in range(8):
  cylinder(b,(mx+side*j*.019,my-.207,3.29),(mx+side*j*.007,my-.27,2.9+abs(j)*.018),.033,'bronze',6,.013)
group(b)
# Infill on opposite side of Sanmin Road. The residential blocks are contextual.
houses=[m for m in bpy.data.meshes if m.name.startswith('鄰里｜')]
for j in range(5):
 for k in range(12):
  x=-111+12*k-13*j;y=-2-15*k-11*j
  if -31<x<13 and -145<y<-99:continue
  if y<-128:continue
  instance(random.choice(houses),x,y,0,(.94,.91,R(.72,1.09)),.65)
  canopy(x-6,y+6,R(.77,1.25))
for j in range(26):
 x,y,z=sport(-46,-50+j*3.75)
 if x>28 and y>-54 and y<38:canopy(x,y,R(.53,.87))
for j in range(33):canopy(R(59,112),R(-121,-110),R(.61,1.1))
for j in range(23):canopy(R(92,96),R(-95,-57),R(.56,1.2))
for j in range(11):parked_car('東側路邊車輛',100.8+j*.66,-93+2.53*j,1.32,'carwhite' if j%3 else 'cardark')
# Trees across the windows are visible from the corridor.
for x in (-43,-38,-33):canopy(x,5,.82)
# Streets and shoulders on the far side of the road.
ribbon('三民路對向人行道',[(-89,32),(-55,-32),(-3,-104),(56,-157)],4.4,.089,'paving')
for i in range(4):
 ribbon('遠景巷路',[(-101-i*13,-1-i*11),(-11-i*13,-117-i*11)],4.5,.056,'asphalt')
for j in range(58):
 x=-86+j*2.42;y=-2-(x+85)*1.16
 if -32<x<18:continue
 canopy(x,y+R(-1,2),R(.58,1.17))
for j in range(22):canopy(R(-39,-11),R(-99,-75),R(.58,1.18))
for j in range(18):canopy(R(-76,-53),R(-8,41),R(.9,1.28))
for j in range(10):canopy(R(-40,-19),R(86,98),R(.74,1.12))
# Gym side glazing and grid framing on the adjacent elevations.
b=Mesh('凱旋樓與後棟｜背面百葉與窗間牆')
for j in range(8):
 for dz in (3.,8.4):
  yy=-94.5+j*3.5;b.box(85.14,yy,dz,.14,2.78,1.8,'glass')
  for dx in (-1.38,0,1.38):b.box(85.25,yy+dx,dz,.1,.07,1.86,'frame')
  b.box(85.22,yy,dz-.96,.4,2.89,.13,'white')
for j in range(10):
 p=Vector(xy(786,120)).lerp(Vector(xy(836,269)),(j+.5)/10)
 a=math.atan2(-149,50)
 for k in range(4):
  obox(b,*p,1.82+3.35*k,2.78,.14,1.79,a,'glass')
  obox(b,*p,.9+3.35*k,2.86,.32,.12,a,'concrete')
for j in range(25):
 xx=-61+j*2.08;yy=arc_y(xx)+11;a=arc_angle(xx)
 for k in range(3):obox(b,xx,yy,1.86+3.5*k,1.17,.20,2.18,a,'primaryglass')
for x in (-62,-10):
 for j in range(3):
  for k in range(3):b.box(x,121+j*3.1,1.94+3.5*k,.19,1.21,2.22,'primaryglass')
group(b)
# Remove turf above the seating tiers. Keep the sunken court's inner edge clear.
terrain=bpy.data.objects['校園地形 | oblique sunken athletics terrace']
for vtx in terrain.data.vertices:
 u0,v0=local(vtx.co.x,vtx.co.y)
 if -43<u0<-28 and -52<v0<54:vtx.co.z=-3.21
terrain.data.update()
# Pedestrian rail and planter beds
for j in range(9):
 instance(blooms,-42+1.58*j,1.46,.01,(1.25,1.24,1.41))
for j in range(6):
 x=-40+j*2.9
 instance(blooms,x,2.86,.01,(1.8,1.64,1.18))
# Close the gap at the retaining edge and replace the sloping grass behind the stage.
b=Mesh('看台｜混凝土背牆與走道')
b.box(-42.1,0,-1.57,.54,105,3.18,'bank')
b.box(-43.48,0,.027,2.52,105,.089,'concrete')
b.box(-35.9,0,-2.95,11.9,21.89,.79,'bank')
group(b,*TC,ANGLE)
# Clear the playing surface, align routes and delineate the edge of the property.
for o in list(bpy.data.objects):
 if o.name.startswith(('Landscape tree','樟樹林冠','庭園樹')):
  u0,v0=local(o.location.x,o.location.y)
  if (-22<u0<22 and 51<v0<85) or (-25<u0<25 and -45<v0<=51):
   bpy.data.objects.remove(o,do_unlink=True)
  elif 9<o.location.x<13 and -23<o.location.y<-16 and o.name.startswith('Landscape tree'):o.location.x+=2.4
ribbon('東側外環道路延伸',[(157.14,-8.33),(169,26),(163,85),(114,147),(54,164),(-95,165),(-102,106)],7,.08,'asphalt')
ribbon('三民路延伸',[(59.5,-147.6),(104,-164),(167,-174),(235,-198)],9,.07,'asphalt')
ribbon('巷道銜接',[(-55,-147),(-28,-124),(-8,-115),(7,-107)],5,.063,'asphalt')
ribbon('鄰里行車道',[(-92,-139),(-66,-149),(-36,-151),(9,-153),(59.5,-147.6)],6,.057,'asphalt')
for j in range(36):
 canopy(R(109,143),R(-101,-56),R(.79,1.45))
for j in range(17):
 canopy(R(36,65),R(-140,-116),R(.8,1.23))
for j in range(17):
 canopy(R(-79,-58),R(109,129),R(.77,1.02))
# Gym east entrance line and a sheltered path along the rear playing courts
b=Mesh('球場｜線條與球架護墊')
for u0 in (-8.6,8.6):
 for v0,side in [(56.6,1),(79.4,-1)]:
  b.box(u0,v0-side*.55,-2.46,.27,.29,1.41,'blue')
  for j in range(48):
   a0=j*tau/48;a1=a0+tau/48
   cylinder(b,(u0+1.61*cos(a0),v0+side*4.8+1.61*sin(a0),-3.084),(u0+1.61*cos(a1),v0+side*4.8+1.61*sin(a1),-3.084),.036,'line',5)
  for j in range(10):
   a0=j*tau/10
   cylinder(b,(u0+.23*cos(a0),v0+side*.35+.23*sin(a0),-.02),(u0+.15*cos(a0+.4),v0+side*.35+.15*sin(a0+.4),-.38),.007,'line',4)
group(b,*TC,ANGLE)
