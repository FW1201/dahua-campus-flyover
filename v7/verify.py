import os,json,hashlib,subprocess as sp,sys
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
os.chdir(Path(__file__).parent.resolve())
check=sp.check_output
def sha(path):
 with open(path,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def pcm(path,t):
 return np.frombuffer(check(['ffmpeg','-v','error','-ss',str(t),'-i',path,'-t','5','-vn','-ac','1','-ar','16000','-f','f32le','-']),'<f4').astype('d')
shots=json.loads(Path('shots.json').read_text())
cues=json.loads(Path('../v5/music/lyrics-timing.json').read_text())['cues']
assert sum(s['seconds'] for s in shots)==94 and len(cues)==18
music='../v5/music/dahua-school-song.mp3'
root={'source_mp3_sha256':sha(music),'blend_sha256':sha('dahua-campus-v7.blend'),'shots':len(shots),'cues':len(cues),'editions':{}}
def inspect(path,final):
 info=json.loads(check(['ffprobe','-v','error','-show_streams','-show_format','-of','json',path]))
 v=info['streams'][0]
 assert(v['width'],v['height'],v['avg_frame_rate'],int(v['nb_frames']))==(3840,2160,'24/1',2256)
 assert abs(float(info['format']['duration'])-94)<.002
 assert len(info['streams'])==1+int(final)
 status={k:v[k] for k in ['width','height','codec_name','pix_fmt','nb_frames','duration','avg_frame_rate','bit_rate','color_space']}
 status['sha256']=sha(path);status['bytes']=Path(path).stat().st_size
 if final:
  audio=info['streams'][1]
  assert audio['codec_name']=='aac' and audio['channels']==2
  status['audio']={k:audio[k] for k in ['codec_name','channels','sample_rate','duration','start_time']}
  status['correlation']=[]
  for t in (13,43,80):
   x=pcm(music,t);y=pcm(path,t);m=min(len(x),len(y));x=x[:m]-x.mean();y=y[:m]-y.mean()
   n=1<<(2*m-1).bit_length()
   cross=np.fft.irfft(np.fft.rfft(y,n)*np.conj(np.fft.rfft(x,n)),n)
   c=np.r_[cross[-1600:],cross[:1601]]/np.sqrt((x@x)*(y@y))
   lag=(int(c.argmax())-1600)/16000
   assert abs(lag)<.04 and c.max()>.97
   status['correlation'].append(dict(start=t,lag_s=lag,correlation=round(float(c.max()),6)))
 fields={int((s['start']+s['end'])/2)-1:s for s in shots}
 pts=[int((s['start']+s['end'])*12) for s in cues]
 P=sp.Popen(['ffmpeg','-xerror','-v','error','-i',path,'-map','0:v:0','-vf','scale=640:360:flags=fast_bilinear','-pix_fmt','rgb24','-f','rawvideo','pipe:1','-map','0:a?','-map','0:v:0','-c:v','copy','-f','null','-'],stdout=sp.PIPE)
 frames={};prev=None;changes=[];lum=[]
 if final:
  # Detect each rendered lyric by its glyph contrast on the lower 48 rows.
  masks=[]
  for i in range(len(cues)):
   im=Image.open('work/plates/%d.png'%i).convert('RGBA').resize((640,48))
   rgb=np.asarray(im)
   ink=(rgb[:,:,0]>158)&(rgb[:,:,3]>223)
   bg=(rgb[:,:,0]<40)&(rgb[:,:,3]>151)
   masks.append(ink.astype('f')/ink.sum()-bg.astype('f')/bg.sum())
  masks=np.stack(masks).astype('f').reshape(len(cues),-1)
  ix=np.where(np.any(masks!=0,axis=0))[0];masks=masks[:,ix]
  scores=[]
 for j in range(2256):
  raw=P.stdout.read(640*360*3)
  assert len(raw)==640*360*3,(path,j)
  a=np.frombuffer(raw,np.uint8).reshape((360,640,3))[::4,::4].astype('f')
  if final:
   region=np.frombuffer(raw,np.uint8).reshape(360,640,3)[-48:,:,1].reshape(-1)[ix]
   scores.append(np.einsum('ij,j->i',masks,region))
  lum.append(float(a.mean()))
  if prev is not None:changes.append(float(np.abs(a-prev).mean()))
  prev=a
  if j in fields or j in pts or j==48:frames[j]=Image.frombytes('RGB',(640,360),raw)
 assert P.stdout.read()==b'' and P.wait()==0
 status.update(full_decode=True,luma_range=[min(lum),max(lum)],identical_sample_pairs=sum(t==0 for t in changes))
 assert min(lum)>20 and max(lum)<245
 root['editions'][path]=status
 if final:
  scores=np.asarray(scores);observed=np.where(scores.max(1)>60,scores.argmax(1),-1)
  expected=np.full(2256,-1);report=[]
  for i,cue in enumerate(cues):
   first=round(cue['start']*24);end=round(cue['end']*24);expected[first:end]=i
   found=np.flatnonzero(observed==i)
   report.append(dict(text=cue['text'],expected_start=first+1,expected_end=end,observed_start=int(found[0]+1) if len(found) else None,observed_end=int(found[-1]+1) if len(found) else None))
  status['lyric_template_mismatch_frames']=(np.flatnonzero(expected!=observed)+1).tolist()
  status['lyric_spans_1_based']=report
  out=Image.new('RGB',(1920,2000),(12,29,35));d=ImageDraw.Draw(out)
  ft=ImageFont.truetype('../v5/fonts/NotoSansCJKtc-Bold.otf',20)
  for j,(ix,s) in enumerate(fields.items()):
   x=j%3*640;y=j//3*400
   out.paste(frames[ix],(x,y));sec=(s['start']-1)//24;d.text((x+16,y+364),f"{sec//60:02d}′{sec%60:02d}″    "+s['name'],font=ft,fill=(249,244,226))
  out.save('shots.jpg',quality=94)
  out=Image.new('RGB',(1280,864))
  for j,ix in enumerate(pts):out.paste(frames[ix].crop((0,264,640,360)),(j%2*640,j//2*96))
  out.save('lyrics-check.jpg',quality=95)
  sp.run(['ffmpeg','-y','-v','error','-ss','2','-i',path,'-frames:v','1','-q:v','2','cover.jpg'],check=True)
 print(path,status,flush=True)
if __name__=='__main__':
 for key in (sys.argv[1:] or ['clean','school-song']):
  inspect('dahua-v7-4K-'+key+'.mp4',key=='school-song')
  Path('work').mkdir(exist_ok=True)
  name='dahua-v7-4K-'+key+'.mp4'
  Path('work/'+key+'.json').write_text(json.dumps({name:root['editions'][name]},indent=2))
 for key in ('clean','school-song'):
  p=Path('work/'+key+'.json')
  if p.exists():
   for name,entry in json.loads(p.read_text()).items():
    if name not in root['editions'] and Path(name).exists() and sha(name)==entry['sha256']:root['editions'][name]=entry
 Path('verification.json').write_text(json.dumps(root,indent=2))
