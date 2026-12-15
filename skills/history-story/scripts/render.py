"""A vertical short editor. All cuts, zooms, type and sound follow the edit clock."""
from pathlib import Path
import bisect, functools, json, math, os, subprocess as sp, tempfile, re
import cv2
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageOps
from sound import mix
cv2.setNumThreads(1)
F=24
A=Path(__file__).resolve().parents[1]/'assets'
INK='#100e18'; GOLD='#ffce18'; PAPER='#ffefc5'; DUSK='#102338'

def chinese(s):return any('\u3400'<=c<='\u9fff' for c in s)
@functools.lru_cache(maxsize=120)
def font(name,size):
    if name=='zh':
        for file,k in [(os.getenv('CJK_FONT',''),0),(A/'NotoSansSC-Bold.otf',0),('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc',2),('/System/Library/Fonts/PingFang.ttc',0),('C:/Windows/Fonts/msyhbd.ttc',0)]:
            if file and Path(file).is_file():return ImageFont.truetype(str(file),size,index=k)
        raise RuntimeError('Set CJK_FONT to a bold Simplified Chinese font file.')
    return ImageFont.truetype(str(A/(name+'.ttf')),size)

def txt(s,size=85,maxw=810,style='Poppins-ExtraBold',color=GOLD,stroke=7,shadow=4,edge=INK):
    kind='zh' if chinese(s) else style
    f=font(kind,size);b=f.getbbox(s,stroke_width=stroke);w=b[2]-b[0]
    if w>maxw:
        size=max(14,int(size*(maxw-2*stroke)/(w-2*stroke)));f=font(kind,size);b=f.getbbox(s,stroke_width=stroke);w=b[2]-b[0]
    img=Image.new('RGBA',(w+12,b[3]-b[1]+shadow+12));d=ImageDraw.Draw(img);p=6-b[0];q=6-b[1]
    if shadow:d.text((p,q+shadow),s,font=f,fill=edge,stroke_width=stroke+1,stroke_fill=edge)
    d.text((p,q),s,font=f,fill=color,stroke_width=stroke,stroke_fill=edge)
    return img

def sprite(im):return cv2.cvtColor(np.array(im),cv2.COLOR_RGBA2BGRA)
def paste(bg,fg,x,y,k=1,alpha=1):
    h,w=fg.shape[:2];r,c=bg.shape[:2]
    if k<.02 or alpha<.001:return
    if abs(k-1)>.002:fg=cv2.resize(fg,(max(1,round(w*k)),max(1,round(h*k))),interpolation=cv2.INTER_AREA if k<.72 else cv2.INTER_LINEAR)
    h,w=fg.shape[:2];left=round(x-w/2);top=round(y-h/2);l=max(0,left);t=max(0,top);rr=min(c,left+w);b=min(r,top+h)
    if l>=rr or t>=b:return
    crop=fg[t-top:b-top,l-left:rr-left];a=crop[:,:,3:4].astype('f')*(min(1,alpha)/255);region=bg[t:b,l:rr];region[:]=region+(crop[:,:,:3].astype('f')-region)*a

def stamp(t):
    t=round(t*1000);return f'{t//3600000:02d}:{t//60000%60:02d}:{t//1000%60:02d},{t%1000:03d}'

def subs(edit,out):
    cues=edit['cues'];srt=[];end=edit['duration'];tiled=[]
    for i,(at,phrase) in enumerate(cues):
        tp=cues[i+1][0] if i+1<len(cues) else end-.08
        text=phrase.strip(); assert 0<=at<tp<=end and text and len(text)<44,(at,tp,text)
        srt.append(f'{i+1}\n{stamp(at)} --> {stamp(tp)}\n{text}\n\n');im=txt(text,85 if not chinese(text) else 89)
        tiled.append((round(at*F),round(tp*F),sprite(im)))
    out.write_text(''.join(srt),encoding='utf8');return tiled

def poster(pic,words,file,alt=False):
    img=ImageOps.fit(Image.open(pic).convert('RGB'),(1080,1920),method=Image.Resampling.LANCZOS)
    data=np.asarray(img,dtype=np.float32);v=np.clip((np.arange(1920)-1230)/680,0,1).reshape(-1,1,1)**1.55
    img=Image.fromarray((data*(1-v*.85)+np.array([11,28,47])*v*.85).astype('uint8')).convert('RGBA')
    layer=Image.new('RGBA',(1050,510));y=12
    for i,w in enumerate(words[:2]):
        sz=[144,209][i] if not chinese(w) else [144,164][i]
        part=txt(w,sz,950,'LilitaOne-Regular',PAPER if i==0 else '#ffcf24',13,9,DUSK)
        layer.alpha_composite(part,((layer.width-part.width)//2,y));y+=part.height-10
    layer=layer.crop(layer.getbbox());layer=layer.rotate(2.75,Image.Resampling.BICUBIC,expand=True)
    img.alpha_composite(layer,((1080-layer.width)//2,1595-layer.height//2));img.convert('RGB').save(file,quality=96,subsampling=0,optimize=True)

def lerp(p):return .5-.5*math.cos(math.pi*max(0,min(1,p)))

class Reader:
    def __init__(self):self.path=None;self.v=None;self.pos=-1
    def get(self,file,ts):
        if self.path!=file:
            if self.v is not None:self.v.release()
            self.path=file;self.v=None;self.pos=-1
            if file.suffix.lower() in ['.jpg','.jpeg','.png','.webp']:
                self.img=cv2.imread(str(file),cv2.IMREAD_COLOR)
                if self.img is None:raise ValueError(f'Bad image {file.name}')
            else:
                self.v=cv2.VideoCapture(str(file),cv2.CAP_FFMPEG,[cv2.CAP_PROP_N_THREADS,2]);self.fps=self.v.get(5);self.total=int(self.v.get(7))
                if self.total<2:raise ValueError(f'Bad video {file.name}')
        if self.v is None:return self.img
        n=round(ts*self.fps)
        if n>self.total+1:raise ValueError(f'Trim past end of {file.name}')
        n=min(self.total-1,n)
        if n<self.pos or n>self.pos+55:self.v.set(1,n);self.pos=n-1
        if self.pos!=n:
            while self.pos<n:
                if not self.v.grab():raise ValueError(f'Decode {file.name}@{ts}')
                self.pos+=1
            ok,self.img=self.v.retrieve()
            if not ok:raise ValueError('Frame retrieval failed')
        return self.img

def crop(im,w,h,z,cx,cy):
    ih,iw=im.shape[:2];height=min(ih,iw*h/w)/z;width=height*w/h
    x=min(iw-width,max(0,cx*iw-width/2));y=min(ih-height,max(0,cy*ih-height/2))
    # Subpixel sampling avoids shimmer in a slow move on a static drawing.
    if w<700:return cv2.resize(im[round(y):round(y+height),round(x):round(x+width)],(w,h),interpolation=cv2.INTER_AREA)
    return cv2.warpAffine(im,np.array([[width/w,0,x],[0,height/h,y]],np.float32),(w,h),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE)

def paint(files,edit,tiles,w):
    rd=Reader();h=w*16//9;scale=w/1080;N=round(edit['duration']*F);shots=edit['shots']
    starts=[round(sh[0]*F) for sh in shots]+[N];pages=[a for a,b,fig in tiles]
    if starts!=sorted(set(starts)) or starts[0]!=0:raise ValueError('Shots need increasing times from zero')
    slate=[]
    for t0,t1,yr,city in edit.get('locations',[]):
        slate.append([t0,t1,sprite(txt(yr,111,751,'DMSerifDisplay-Regular',PAPER,4,4,DUSK)),sprite(txt(city,130,870,'DMSerifDisplay-Regular',PAPER,4,4,DUSK))])
    # Timed, drawn transitions. Each covers a single cut. Most edits are hard cuts.
    beats={}
    for i,shot in enumerate(shots):
        if shot[-1] in ('wipe','iris'):
            for k in range(-4,5):beats[starts[i]+k]=(k,shot[-1])
    for i,(_,key,a,b,z0,z1,cx,cy,how) in enumerate(shots):
        n=starts[i+1]-starts[i]
        if not (0<=a<b and 1<=z0<=3 and 1<=z1<=3 and 0<=cx<=1 and 0<=cy<=1):raise ValueError('Invalid source crop')
        for k in range(n):
            fr=k+starts[i];t=fr/F;u=k/max(1,n-1);ease=lerp(u);z=z0+(z1-z0)*ease
            if how=='hit':z+=.075*(1-lerp(k/6))
            frame=crop(rd.get(files[key],a+(b-a)*u),w,h,z,cx,cy)
            if fr in beats:
                delta,how2=beats[fr];pr=lerp((delta+4)/8)
                if how2=='iris':
                    radius=round(math.hypot(w,h)*.54*lerp(abs(delta)/4));mask=np.zeros((h,w),np.uint8)
                    cv2.circle(mask,(w//2,h//2),max(2,radius),255,-1);frame[mask==0]=(47,28,12)
                    cv2.circle(frame,(w//2,h//2),radius,(127,220,247),max(2,round(10*scale)),cv2.LINE_AA)
                else:
                    x=round(w*(3.45*pr-1.72));sw=round(w*1.41)
                    for d,c in [(0,(59,35,13)),(-37,(180,233,238)),(-78,(209,220,124)),(-120,(87,74,25))]:
                        mid=x+round(d*scale);diff=round(w*.31)
                        color=c
                        cv2.fillConvexPoly(frame,np.array([(mid+diff,0),(mid+sw+diff,0),(mid+sw-diff,h),(mid-diff,h)],np.int32),color,cv2.LINE_AA)
            for ta,tb,year,city in slate:
                if ta<=t<tb:
                    for j,im in enumerate([year,city]):
                        q=lerp((t-ta-j*.09)/.21);r=lerp((tb-t)/.125);paste(frame,im,w*.5,h*(.18+j*.061)+scale*24*(1-q),scale*(.86+.14*q)*(.95+.05*r),q*r)
            idx=bisect.bisect_right(pages,fr)-1
            if idx>=0:
                first,last,im=tiles[idx];age=fr-first
                if fr<last:
                    # Pages arrive on the leading word, as in the two reference cuts.
                    punch=[.913,.995,1.022,1.007][age] if age<4 else 1
                    paste(frame,im,w*.492,h*.805+max(0,2-age)*scale*4,scale*punch*(.988 if fr==last-1 else 1),.83 if age==0 else .98 if fr==last-1 else 1)
            yield frame
    if rd.v:rd.v.release()

def probe(file):
    return json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(file)]))

def check(movie,n,w):
    info=probe(movie);v=next(s for s in info['streams'] if s['codec_type']=='video');a=next(s for s in info['streams'] if s['codec_type']=='audio');duration=float(v['duration']);drift=abs(duration-float(a['duration']))
    if not (v['width']==w and v['height']*9==16*w and v['codec_name']=='h264' and a['codec_name']=='aac' and int(v['nb_frames'])==n and 60<=duration<=90 and drift<=.084):raise ValueError('Duration, codec or stream length mismatch')
    return dict(width=w,height=v['height'],frames=n,seconds=duration,fps=F,drift=round(drift,4),bytes=movie.stat().st_size)

def render(plan,out,only='both',preview=False):
    plan=Path(plan).resolve();out=Path(out);out.mkdir(exist_ok=True,parents=True);j=json.loads(plan.read_text());files={k:(plan.parent/v).resolve() for k,v in j['files'].items()}
    if not all(p.is_relative_to(plan.parent) and p.is_file() for p in files.values()):raise ValueError('Missing media or asset outside the job')
    report={};w=432 if preview else 1080;h=w*16//9
    for lang,e in j['edits'].items():
        if lang not in ('en','zh') or only not in ('both',lang):continue
        base=out/('film-'+lang);N=round(e['duration']*F);tiles=subs(e,base.with_suffix('.srt'))
        if 'cover' in files:poster(files['cover'],e['poster'],out/f'cover-{lang}.jpg')
        with tempfile.TemporaryDirectory() as tmp:
            wave=Path(tmp)/'mix.wav';mix(files,e,wave);video=Path(tmp)/'cut.mp4'
            args=['ffmpeg','-hide_banner','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{w}x{h}','-framerate',str(F),'-i','-','-i',str(wave),'-c:v','libx264','-preset','ultrafast' if preview else 'fast','-threads','3','-crf','20' if preview else '16','-maxrate','2600k' if preview else '6800k','-bufsize','9800k','-pix_fmt','yuv420p','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-g','48','-c:a','aac','-b:a','192k','-ar','48000','-movflags','+faststart',str(video)]
            enc=sp.Popen(args,stdin=sp.PIPE)
            try:
                for i,frame in enumerate(paint(files,e,tiles,w)):
                    enc.stdin.write(memoryview(np.ascontiguousarray(frame)))
                    if i%360==0:print(lang,i,'/',N,flush=True)
            finally:enc.stdin.close();code=enc.wait()
            if code:raise RuntimeError('ffmpeg encode failed')
            report[lang]=dict(check(video,N,w),cues=len(tiles),shots=len(e['shots']))
            import shutil
            shutil.move(str(video),str(base.with_suffix('.mp4')))
    if not report:raise ValueError('Requested language missing')
    (out/'qc.json').write_text(json.dumps(report,indent=2));return report

if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser();p.add_argument('plan');p.add_argument('out');p.add_argument('--lang',default='both');p.add_argument('--preview',action='store_true');x=p.parse_args();print(render(x.plan,x.out,x.lang,x.preview))
