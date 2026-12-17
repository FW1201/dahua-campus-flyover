"""Typography plates, timed at the film's 24 fps."""
import os,json,shutil
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
os.chdir(Path(__file__).resolve().parent)
folder=Path('work/plates');folder.mkdir(exist_ok=True,parents=True)
def font(size):return ImageFont.truetype('../v5/fonts/NotoSansCJKtc-Bold.otf',size)
w,h=3840,2160
alpha=np.clip((1.-np.arange(w)/2350),0,1)**1.1*202
plate=Image.new('RGBA',(w,h),(7,24,31,255))
plate.putalpha(Image.fromarray(np.repeat(alpha[None,:],h,axis=0).astype('uint8')))
d=ImageDraw.Draw(plate);gold=(248,209,135,255);white=(255,254,244,255)
def tracked(x,y,txt,sz,spacing,col):
 ft=font(sz)
 for c in txt:
  d.text((x,y),c,font=ft,fill=col,anchor='lm');x+=ft.getlength(c)+spacing
tracked(208,730,'桃園  楊梅',50,12,gold)
d.rectangle((210,820,344,827),fill=gold)
tracked(185,1010,'大華中學',232,14,white)
tracked(205,1240,'校園巡禮',82,20,white)
tracked(210,1410,'TA HWA HIGH SCHOOL',33,7,gold)
plate.save('work/title.png',compress_level=2)
cues=json.loads(Path('../v5/music/lyrics-timing.json').read_text())['cues']
shutil.copyfile('../v5/music/lyrics.srt','lyrics.srt')
def save(p,name):p.save(folder/(name+'.png'),compress_level=2)
lines=['ffconcat version 1.0']
def event(name,dt):
 lines.extend([f"file '{name}.png'","option framerate 24",f'duration {dt/24:.9f}'])
blank=Image.new('RGBA',(w,288));save(blank,'blank');event('blank',round(cues[0]['start']*24))
for i,c in enumerate(cues):
 ft=font(88);text=c['text'];length=ft.getlength(text)
 overlay=blank.copy();dr=ImageDraw.Draw(overlay)
 left=(w-length)/2
 dr.rounded_rectangle((left-68,36,w-left+68,190),radius=18,fill=(8,22,29,157))
 dr.text((w//2,107),text,anchor='mm',font=ft,fill=white,stroke_width=2,stroke_fill=(12,20,26,175))
 save(overlay,str(i))
 event(str(i),round(c['end']*24)-round(c['start']*24))
 if i+1<len(cues):
  gap=round(cues[i+1]['start']*24)-round(c['end']*24)
  if gap>0:event('blank',gap)
event('blank',1)
(folder/'timing.txt').write_text('\n'.join(lines)+'\n')
