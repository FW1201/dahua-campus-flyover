"""Contact sheet using actual encoded frames and uncropped project references."""
from PIL import Image,ImageDraw,ImageFont,ImageOps
from pathlib import Path
from io import BytesIO
import os,subprocess as sp
os.chdir(Path(__file__).resolve().parent)
old='../v6/dahua-v6-4K-clean.mp4';new='dahua-v7-4K-clean.mp4'
def frame(file,t):
 return Image.open(BytesIO(sp.check_output(['ffmpeg','-v','error','-ss',str(t),'-i',file,'-frames:v','1','-vf','scale=640:360','-f','image2pipe','-c:v','png','pipe:1']))).convert('RGB')
def ft(sz):return ImageFont.truetype('../v5/fonts/NotoSansCJKtc-Bold.otf',sz)
rows=[('空拍全景',frame('../assets/reference-drone.mp4',20),4,4),
 ('校門與警衛室','校門圖片細節.jpeg',14,14),
 ('前庭與月牙綠籬','校門口孔子雕像.jpeg',18,18),
 ('德賢樓','前庭行政樓細節.jpeg',24.5,24.5),
 ('凱旋樓','../v3/reference/凱旋樓.jpeg',31,31),
 ('教學區水池','../v3/reference/教學區水池.jpg',42,42),
 ('小學部立面','小學部_校方網站立面參考.jpg',67,67),
 ('下沉操場與看台','操場圖片.jpg',79.5,79.5),
 ('操場上空回望','空拍校地.jpg',90,90)]
W=2020;H=154+len(rows)*432
page=Image.new('RGB',(W,H),'#0C2129');d=ImageDraw.Draw(page)
d.text((36,22),'大華中學  /  校園巡禮',font=ft(38),fill='#F5F3E9')
for i,label in enumerate(['專案空拍與照片','V6   前版畫面','V7   新版畫面']):
 d.text((34+i*656,94),label,font=ft(27),fill='#EDC27C')
for j,(name,ref,t1,t2) in enumerate(rows):
 if isinstance(ref,str):ref=Image.open(ref if ref.startswith('../') else '../v5/reference/provided/'+ref).convert('RGB')
 y=142+j*432
 for i,pic in enumerate((ref,frame(old,t1),frame(new,t2))):
  x=34+i*656
  page.paste(ImageOps.pad(pic,(640,360),color='#162F38'),(x,y))
  label=name if i==0 else '%02d  /  %02d′%02d″'%(j+1,int([0,t1,t2][i])//60,int([0,t1,t2][i])%60)
  d.text((x,y+370),label,font=ft(22),fill='#DBE4E5')
page.save('comparison.jpg',quality=93,subsampling=0)
