import json,subprocess,sys
from PIL import Image,ImageDraw
from pathlib import Path
frames=[]
for s in json.load(open('shots.json')):
 a,b=s['start'],s['end']
 frames.extend([a,(a+b)//2,b] if 'all' in sys.argv else [(a+b)//2])
w=960;h=w*9//16;small=480
out=Image.new('RGB',(3*small,(small*9//16+19)*(len(frames)//3)));d=ImageDraw.Draw(out)
p=subprocess.Popen(['work/render',str(w),'4','0','0',*map(str,frames)],stdout=subprocess.PIPE)
for i,f in enumerate(frames):
 im=Image.frombytes('RGBA',(w,h),p.stdout.read(w*h*4),'raw','BGRA').convert('RGB')
 im.save(f'work/p{f}.jpg',quality=95)
 x,y=i%3*small,i//3*(small*9//16+19);out.paste(im.resize((small,small*9//16)),(x,y));d.text((x+8,y+small*9//16+2),str(f))
assert p.wait()==0
for i in range(len(frames)//15):out.crop((0,i*1445,1440,(i+1)*1445)).save(f'work/sheet{i}.jpg',quality=94)
