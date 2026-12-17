"""A short matched-time two-up made exclusively from the encoded clean editions."""
from pathlib import Path
import json,os,subprocess as sp
from PIL import Image,ImageDraw,ImageFont
os.chdir(Path(__file__).resolve().parent)
previous='../v6/dahua-v6-4K-clean.mp4'
current='dahua-v7-4K-clean.mp4'
sections=[(2,'校園全景'),(16.5,'孔子像與前庭'),(22.5,'德賢樓'),(40.5,'教學區水池'),(65,'小學部'),(78.5,'看台與跑道')]
output='dahua-v6-v7-motion.mp4'
font='../v5/fonts/NotoSansCJKtc-Bold.otf'
ft=ImageFont.truetype(font,32)
small=ImageFont.truetype(font,22)
folder=Path('work/matched');folder.mkdir(exist_ok=True,parents=True)
clips=[]
def run(*args):
 sp.run(['ffmpeg','-y','-nostdin','-v','error',*args],check=True)
for i,(t,name) in enumerate(sections):
 banner=Image.new('RGB',(2560,90),'#10252E');draw=ImageDraw.Draw(banner)
 for x,label in ((0,'V6    前版'),(1280,'V7    新版')):
  draw.rectangle((x+32,29,x+37,61),fill='#F0C685' if x else '#9CB4BC')
  draw.text((x+58,43),label,fill='#FCFCF6',font=ft,anchor='lm')
  draw.text((x+1242,44),name,fill='#F0C685' if x else '#BCD0D6',font=ft,anchor='rm')
 banner.save(folder/'banner.png')
 cmd=[]
 for file in [previous,current]:cmd.extend(['-ss',str(t),'-t','4','-i',file])
 one='scale=1280:720:flags=lanczos:out_color_matrix=bt709,setsar=1,setpts=PTS-STARTPTS,format=yuv420p'
 f=f'[0:v]{one}[old];[1:v]{one}[new];[old][new]hstack=shortest=1[body];[2:v]scale=out_color_matrix=bt709,format=yuv420p[head];[head][body]vstack=shortest=1[v]'
 clip=f'{i}.mp4'
 run(*cmd,'-framerate','24','-loop','1','-i',str(folder/'banner.png'),'-filter_complex',f,'-map','[v]','-an','-frames:v','96','-c:v','libx264','-threads','5','-preset','veryfast','-crf','16','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709',str(folder/clip))
 clips.append("file '%s'"%clip)
 print(name,flush=True)
(folder/'edits.txt').write_text('\n'.join(clips)+'\n')
run('-f','concat','-safe','1','-i',str(folder/'edits.txt'),'-c','copy','-movflags','+faststart',output)
info=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-count_frames','-of','json',output]))['streams'][0]
assert (int(info['nb_read_frames']),int(float(info['duration'])))==(576,24)
run('-i',output,'-vf','select=eq(mod(n\\,96)\\,48),scale=1024:324,tile=1x6','-frames:v','1','-q:v','2',str(folder/'sheet.jpg'))
