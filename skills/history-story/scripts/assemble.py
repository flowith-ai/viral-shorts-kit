"""Conform a new 12-beat production to its two actual narrations."""
from pathlib import Path
import shutil, numpy as np, cv2, json, itertools, hashlib
from PIL import Image,ImageOps
from plan import load,save,verify,ROOT
from captions import prepare_voice,align,transcribe
from sound import SR
from render import render


def check_key(path):
    with Image.open(path) as im:
        if min(im.size)<400 or abs(im.width/im.height-9/16)>.05:raise ValueError('Expected full-bleed vertical illustration: '+path.name)
        im.verify()


def sections(file):
    """Choose one strong separation near each expected cut. Distrust fast pans."""
    v=cv2.VideoCapture(str(file));fps=v.get(5);n=round(v.get(7));w=v.get(3);h=v.get(4)
    if fps<1 or h<400 or abs(w/h-9/16)>.05 or not 13<n/fps<17:raise ValueError('Expected a vertical 15 s reel: '+file.name)
    last=None;peaks=[];selected=[];stats=[]
    for i in range(n):
        ok,im=v.read()
        if not ok:raise ValueError('Truncated video')
        sm=cv2.resize(im,(36,64),interpolation=cv2.INTER_AREA)
        if last is not None:peaks.append((i,float(cv2.absdiff(sm,last).mean())))
        last=sm
    for j in (1,2):
        expected=j*n/3;frame,delta=max([(f,v) for f,v in peaks if abs(f-expected)<2.25*fps],key=lambda x:x[1]-abs(x[0]-expected)/fps*5)
        selected.append(frame if delta>=21 else round(expected));stats.append(round(delta,1))
    edges=[0]+selected+[n];v.release()
    return [[(i+1)/fps,(k-2)/fps] for i,k in zip(edges,edges[1:])],stats


def conform(job,allow_stills=True):
    job=Path(job);story=load(job/'story.json');verify(story);files={};warnings=[];segments=[];scores={}
    for i in range(1,13):
        k=f'K{i:02d}';key=job/(k+'.png');check_key(key);files[k]=key.name
    files['cover']=files['K01'];shutil.copyfile(ROOT/'assets/score.mp3',job/'score.mp3');files['score']='score.mp3'
    for i in range(4):
        k=f'R{i+1}';reel=job/(k+'.mp4')
        if reel.exists():
            try:
                ranges,quality=sections(reel);scores[k]=quality
                if min(quality)<21:warnings.append(k+' uncertain scene boundary; review its two cuts.')
                files[k]=reel.name;segments.extend((k,a,b) for a,b in ranges);continue
            except ValueError as ex:
                if not allow_stills:raise
                warnings.append(str(ex))
        if not allow_stills:raise FileNotFoundError(reel)
        segments.extend((f'K{n:02d}',0,1) for n in range(i*3+1,i*3+4));warnings.append(k+' replaced with three moving keys.')
    if not scores:raise ValueError('No animation available. Supply at least one decodable 15s clip.')
    plan={'subject':story['subject'],'title':story['subject'],'files':files,'edits':{}};coverage={}
    for lang in ('en','zh'):
        x=prepare_voice(job/f'voice-{lang}.mp3',job,lang);files[lang]=lang+'-cut.wav'
        words=transcribe(x,lang,job/f'asr-{lang}.json')
        cues,times,coverage[lang]=align([b[lang] for b in story['beats']],words,len(x)/SR+.70,lang)
        if coverage[lang]<.90:warnings.append(f'{lang}: check low confidence ASR spans against narration.')
        shots=[];fx=[];rests=[]
        for i,(key,a,b) in enumerate(segments):
            start,end=times[i:i+2];duration=end-start
            if not .5<=duration<=24:raise ValueError(f'{lang} beat {i+1} is {duration:.1f}s: check narration against script')
            if not 1.6<=duration<=13.8:warnings.append(f'{lang} beat {i+1} runs {duration:.1f}s: check its pace.')
            # Punch in along with the words, never add empty time to pad an edit.
            count=max(1,min(9,round(duration/2.12)));nominal=[start+duration*j/count for j in range(1,count)]
            hits=[min([t for t,_ in cues if abs(t-n)<.40] or [n],key=lambda t:abs(t-n)) for n in nominal]
            boundaries=[start]+hits+[end]
            for j,t in enumerate(boundaries[:-1]):
                m=(t-start)/duration;l=(boundaries[j+1]-start)/duration
                z0,z1=[(1.045,1.107),(1.265,1.205),(1.02,1.074),(1.20,1.285),(1.03,1.10)][j%5]
                how='cut' if j else {3:'wipe',6:'iris',9:'hit',11:'hit'}.get(i,'cut')
                still=f'K{i+1:02d}'
                if key!=still and still in files and duration>8.5 and j%3==2:      # a long beat returns to its drawing instead of slowing the clip to a crawl
                    shots.append([t,still,0,1,z0,z1,.5,.47,how]);continue
                shots.append([t,key,round(a+(b-a)*m,3),round(a+(b-a)*l,3),z0,z1,.5,.47,how])
            sound=story['beats'][i]['sound']
            if sound!='none':fx.append([round(start+.09,3),sound,.57])
            if i in (3,6,11):rests.append([start,min(start+1.21,end)])
        plan['edits'][lang]={'voice':lang,'music':'score','duration':times[-1],'cues':cues,'poster':story['poster_'+lang],'shots':shots,'fx':fx,'rests':rests}
    save(job/'cut.json',plan);save(job/'review.json',dict(warnings=warnings,matched_letters=coverage,cut_strength=scores))
    for w in warnings:print('REVIEW:',w)
    return job/'cut.json'
