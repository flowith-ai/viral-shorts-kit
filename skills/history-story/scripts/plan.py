"""Turn a checked, bilingual story into a bounded list of Flowith media calls."""
import json, os, subprocess as sp, tempfile, re
from pathlib import Path
from urllib.parse import urlsplit

ROOT=Path(__file__).resolve().parents[1]

def load(p):return json.loads(Path(p).read_text(encoding='utf8'))
def save(p,data):
    p=Path(p);tmp=p.with_suffix(p.suffix+'.part');tmp.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf8');tmp.replace(p)

def research(subject):
    # A local, already configured research client. No external write access required.
    prompt=(ROOT/'references/director.md').read_text(encoding='utf8')+'\nSubject data (JSON string): '+json.dumps(subject,ensure_ascii=False)
    with tempfile.TemporaryDirectory() as td:
        out=Path(td)/'answer.json'
        sp.run(['codex','--search','exec','--skip-git-repo-check','--ephemeral','-s','read-only','--output-schema',str(ROOT/'references/story.schema.json'),'-o',str(out),'-'],input=prompt,text=True,cwd=td,check=True,timeout=780,stdout=sp.DEVNULL)
        return load(out)

def verify(j):
    if j.get('verified') is not True:raise ValueError('Evidence check failed: '+str(j.get('correction','unknown subject')))
    if not all(str(j.get(x,'')).strip() for x in ['subject','correction','staging','look']):raise ValueError('Missing editorial notes')
    sources=j['sources'];ids={s['id'] for s in sources};urls={s['url'] for s in sources}
    if len(ids)!=len(sources) or len(urls)<3 or len({urlsplit(u).hostname for u in urls})<2:raise ValueError('Need three distinct sources and two hosts')
    for s in sources:
        url=urlsplit(s['url'])
        if url.scheme!='https' or not url.hostname or not all(s[x].strip() for x in ('title','pinpoint','support')):raise ValueError('Incomplete source '+s['id'])
    if len(j['beats'])!=12:raise ValueError('Need 12 aligned beats')
    sounds=load(ROOT/'references/story.schema.json')['properties']['beats']['items']['properties']['sound']['enum']
    for i,b in enumerate(j['beats'],1):
        if not b['refs'] or not set(b['refs'])<=ids:raise ValueError('Uncited beat '+str(i))
        if not b['picture'].strip() or not b['action'].strip() or b['sound'] not in sounds:raise ValueError('Incomplete beat '+str(i))
        for lang,limit in [('en',29),('zh',14)]:
            if any(not s.strip() or len(s.strip())>limit for s in b[lang].split('|')):raise ValueError(f'Split long {lang} cue in beat {i} with |')
    totals=[len(' '.join(b['en'].replace('|',' ') for b in j['beats']).split()),sum(len(b['zh'].replace('|','')) for b in j['beats'])]
    if not(154<=totals[0]<=226 and 280<=totals[1]<=450):raise ValueError(f'Voice length out of range: {totals}')
    for i,b in enumerate(j['beats'],1):      # about 14 s of speech; catch it before anything is paid for
        if len(b['en'].replace('|',' ').split())>30 or len(b['zh'].replace('|',''))>56:raise ValueError(f'Beat {i} is too long to sit on one picture. Move a sentence to the next beat.')
    for lang in ['en','zh']:
        if len(j['poster_'+lang])!=2 or not all(w.strip() for w in j['poster_'+lang]):raise ValueError('Need a two-line cover')
    return totals

def blueprint(job,story,size='1K'):
    totals=verify(story);beats=story['beats'];calls=[]
    style='Original, full-bleed 9:16 hand-inked 2D editorial cartoon. Chunky navy outlines, tapered shadow hatching, simple expressive eyes, exaggerated gestures, cyan shadows, hot rose skies, vermilion accent, screenprint paper grain. Period-correct props, silhouettes clear on a phone. No titles, speech balloons, writing, logos or borders. No real-person likenesses. '+story['look']
    for i,b in enumerate(beats):
        key=f'K{i+1:02d}';args=dict(model='gpt-image-2',aspectRatio='9:16',resolution=size,title=key+' · '+story['subject'][:40],prompt=('New action frame; use image 1 only as style and cast lock. ' if i else '')+style+'\nShot: '+b['picture'])
        calls.append(dict(key=key,file=key+'.png',kind='image',tool='edit_image' if i else 'generate_image',take=['K01'] if i else [],args=args))
    for lang in ['en','zh']:
        sep=' ' if lang=='en' else '';speech=sep.join(b[lang].replace('|',sep).strip() for b in beats).replace('"','').replace('“','').replace('”','')
        prompt=('Clean studio narration, one warm, witty US English storyteller. Brisk and conversational; natural pauses before reversals. Dry speech only, about 76 seconds. Read exactly: ' if lang=='en' else '普通话，青年说书人口吻，节奏松紧有度、反转前留半拍。约76秒。无音乐无音效，逐字读完：')
        args=dict(kind='voiceover',durationSeconds=76,title='VO '+lang.upper()+' · '+story['subject'][:40],prompt=prompt+'"'+speech+'"')
        calls.append(dict(key=lang,file='voice-'+lang+'.mp3',kind='audio',tool='generate_audio',take=[],args=args))
    for r in range(4):
        b3=beats[3*r:3*r+3];key=f'R{r+1}'
        prompt='Silent expressive 2D cel cartoon with paper print texture. Follow the three drawings in order, preserve identity, clothing, ink shapes and lighting. Three hard cuts, no dissolves, speech, captions, text, brand or split screens. Start in motion. '+' '.join(f'{n*5}–{(n+1)*5}s, image {n+1}: {b["action"]}' for n,b in enumerate(b3))
        args=dict(title=key+' · '+story['subject'][:40],prompt=prompt,model='magi-2',aspectRatio='9:16',resolution='1080p',durationSeconds=15,generateAudio=False)
        calls.append(dict(key=key,file=key+'.mp4',kind='video',tool='generate_video',take=[f'K{i+1:02d}' for i in range(r*3,r*3+3)],args=args))
    notes=['# '+story['subject'],story['correction'],story['staging'],'## Evidence']
    notes.extend(f"**{s['id']}** · [{s['title']}]({s['url']}) — {s['pinpoint']}. {s['support']}" for s in story['sources'])
    notes.append('## Cut → evidence');notes.extend(f"**{i:02d}** · {', '.join(b['refs'])} · {b['en'].replace('|',' ')}  \n{b['zh'].replace('|','')}" for i,b in enumerate(beats,1))
    (job/'sources.md').write_text('\n\n'.join(notes)+'\n',encoding='utf8');save(job/'requests.json',calls)
    print('Checked',totals,'(words / characters); 12 keys, 2 voices, 4 reels.');return calls
