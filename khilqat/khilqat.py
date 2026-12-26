"""khilqat.py : writes ONE new Khilqat 3D script into khilqat/out/ when the stock of hamzakhalil7271/khilqat-3d-shorts is low.
Facts only from Wikipedia text that is downloaded first and quoted by a second pass. The Quran part is never written by AI: it is copied from kits.json."""
import glob,json,os,random,re,sys,urllib.parse
R=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(R,'..'))
from writer import ask,http,wiki,norm,KEY
K=json.load(open(R+'/kits.json',encoding='utf-8')); REPO='https://api.github.com/repos/hamzakhalil7271/khilqat-3d-shorts/contents/'; H={'Authorization':'Bearer '+os.environ['GH_TOKEN']} if os.environ.get('GH_TOKEN') else {}
UR=re.compile(r'^[\u0600-\u06FF\s،۔؟!]+$'); RO=re.compile(r"^[A-Za-z',.!?\s-]+$")
def check(E,k):
    b=[]; S=E.get('facts') or []
    if not 3<=len(S)<=4: b.append('facts must have 3 or 4 entries')
    if len({s.get('shot') for s in S})!=len(S): b.append('every fact needs a different shot')
    for n,s in [('hook',E.get('hook') or {}),('end',E.get('end') or {})]+[(f'fact {i+1}',s) for i,s in enumerate(S)]:
        u,r=str(s.get('ur','')),str(s.get('ro',''))
        if not UR.match(u) or re.search(r'[\u0660-\u0669\u06F0-\u06F9]',u): b.append(n+': ur must be Urdu script only, numbers as words, no digits')
        if not RO.match(r): b.append(n+': ro must be plain latin letters only, numbers as words')
        if len(u.split())!=len(r.split()): b.append(f'{n}: ur has {len(u.split())} words but ro has {len(r.split())}; they must match word by word')
        if not 5<=len(r.split())<=24: b.append(n+': use 5 to 24 words')
        if n[0]=='f' and s.get('shot') not in k['shots']: b.append(n+': unknown shot')
        if n[0]=='f' and not re.match(r'^[A-Z0-9 +%.,/-]{0,20}$',str(s.get('tag',''))): b.append(n+': tag max 20 characters, capital latin letters and digits')
    if not str((E.get('end') or {}).get('ro','')).startswith('Sochein,'): b.append('end must start with "Sochein," / "سوچیں،"')
    if not 12<=len(str(E.get('title','')))<=80 or not re.match(r"^[A-Za-z0-9',.!?%\s-]+$",str(E.get('title',''))): b.append('title 12-80 characters, Roman Urdu')
    if not 30<=len(str(E.get('caption','')))<=220 or re.search(r'[\u0600-\u06FF]',str(E.get('caption',''))): b.append('caption 30-220 characters, Roman Urdu')
    if not isinstance(E.get('key'),list): b.append('key must be a list')
    return b
def main():
    ls=lambda p:[x['name'] for x in http(REPO+p,h=H)]
    top=set(ls('topics')); ready={x[:-5] for x in ls('ready') if x.endswith('.json')}; out=[json.load(open(f,encoding='utf-8')) for f in sorted(glob.glob(R+'/out/*.json'))]; ids={o['id'] for o in out}
    left=len((top|ids)-ready); print('stock',left)
    if left>=int(os.environ.get('TARGET','20')): print('enough stock'); return
    if not KEY: sys.exit('no GEMINI_API_KEY')
    cnt={s:sum(o['subject']==s for o in out) for s in K}; last=[o['subject'] for o in out[-6:]]; order=sorted((s for s in K if s not in last),key=lambda s:(cnt[s],random.random()))
    ok=False
    for s in order[:3]:
        try: ok=bool(write(s,out))
        except (KeyError,TypeError,AttributeError,ValueError,OSError) as x: print('failed',s,repr(x))
        except SystemExit as x: print(x); break
        if ok: break
    if not ok and left<6: sys.exit('Khilqat 3D: stock is low and no new script could be written')
def write(s,out):
    k=K[s]; src=[w for w in (wiki(t) for t in random.sample(k['wiki'],min(2,len(k['wiki'])))) if w]
    if not src: return print('no source',s)
    text='\n\n'.join(f'### {t}\n{x}' for t,x in src); used=k['used']+[x['ro'] for o in out if o['subject']==s for x in o['scenes'] if x['id'] not in('ayat','end')]; errs=''
    ex=json.load(open(R+'/example.json',encoding='utf-8'))
    for tr in range(4):
        E=ask(f'''Write one script for a 25 second 3D short in simple spoken Pakistani Urdu about: {s}. It shows the wonders of creation with surprising TRUE facts.
Use ONLY facts stated in the SOURCE TEXT. Do not repeat these facts, already used: {json.dumps(used)}
Do not write anything about religion, Allah, Quran or evolution: a verse is added later by the owner. Nothing about sex, killing, hunting, disease advice or medicine.
Every line comes twice: "ur" (Urdu script, no digits, no English letters, numbers as words) and "ro" (the same words in Roman Urdu). ur and ro must have exactly the same number of space-separated words in the same order; write joined words the same way in both.
hook: the most surprising fact, one short exclamation, 6-14 words. facts: 3 or 4 short sentences, 7-20 words each, natural flow. end: a short thoughtful question that starts with "Sochein," ("سوچیں،") and wonders at how perfectly this was made.
Every fact picks one shot that fits what is said, each shot once: {json.dumps(k['shots'])}
tag: text on screen for that fact, max 20 characters, capital Roman Urdu or a number such as "12 GHANTE", or "".
title: Roman Urdu, curiosity, 12-80 characters. caption: one Roman Urdu sentence with the best fact. key: 6-12 important Roman Urdu words from ro, lower case.
Example of a perfect answer (another subject): {json.dumps(ex,ensure_ascii=False)}
{errs}
Return one JSON object with title, caption, hook, facts, end, key.
SOURCE TEXT:
{text}''',.8)
        b=check(E,k)
        if b: errs='Fix these problems of your last try: '+'; '.join(b)+'\nYour last try: '+json.dumps(E,ensure_ascii=False); print(tr,s,b); continue
        L=[dict(line=n,**x) for n,x in [('hook',E['hook'])]+[(f'fact{i+1}',x) for i,x in enumerate(E['facts'])]+[('title',dict(ro=E['title'])),('caption',dict(ro=E['caption']))]]
        V=ask(f'''You are a strict fact checker and Urdu editor. For every line decide if the claim is fully supported by the SOURCE TEXT with no exaggeration, and if ur and ro say the same. The tag must be true as well. Mark ok=false for anything about religion, for a line that repeats one of these: {json.dumps(used)}, and for a picture ("shot") that contradicts the words.
JSON: {{"lines":[{{"line":"hook","ok":true,"quote":"exact words copied from the source that prove it","problem":""}}],"urdu_score":1-10,"hook_score":1-10,"end_ok":true,"urdu_problem":""}}
SHOTS: {json.dumps(k['shots'])}
SCRIPT: {json.dumps(L,ensure_ascii=False)}
END QUESTION: {json.dumps(E['end'],ensure_ascii=False)}
SOURCE TEXT:
{text}''',0)
        nt=norm(text); vs={v.get('line'):v for v in V.get('lines',[])}; b=[]
        for l in L:
            v=vs.get(l['line']) or {}; q=norm(str(v.get('quote','')))
            if not v.get('ok'): b.append(f"{l['line']}: {v.get('problem') or 'not checked'}")
            elif not(len(q)>12 and q in nt): b.append(f"{l['line']}: no exact proof in the source")
        if min(V.get('urdu_score',0),V.get('hook_score',0))<8 or not V.get('end_ok'): b.append(f"Urdu {V.get('urdu_score')} hook {V.get('hook_score')} end {V.get('end_ok')}: {V.get('urdu_problem')}")
        if b: errs='Fix these problems of your last try: '+'; '.join(b)+'\nYour last try: '+json.dumps(E,ensure_ascii=False); print(tr,s,b); continue
        n=1+max([int(o['id'][1:4]) for o in out] or [0]); B=k['base']; c=lambda x:{'ur':' '.join(x['ur'].split()),'ro':' '.join(x['ro'].split())}
        sc=[dict(id='hook',src=B+':hook',tag='',**c(E['hook']))]+[dict(id=x['shot'],src=B+':'+x['shot'],tag=x.get('tag',''),**c(x)) for x in E['facts']]+[dict(id='ayat',src=B+':ayat',**k['ayat']),dict(id='end',src=B+':end',tag='',**c(E['end']))]
        if any(x['shot']=='end' for x in E['facts']): sc[-1].update(src=B+':hook',id='end')
        o=dict(id=f"a{n:03d}-{s}",subject=s,title=E['title'],caption=[E['caption'],k['cap'],sc[-1]['ro']+' 👇'],hashtags='#khilqat3d '+' '.join(k['tags'])+' #quran #3danimation',sources=['https://en.wikipedia.org/wiki/'+urllib.parse.quote(t.replace(' ','_')) for t,_ in src]+k['quran'],scenes=sc,key=[str(x).lower() for x in E['key']][:14]+['allah','quran','kis'],buzz=k['buzz'],flip=n%2,by='gemini')
        if k.get('beat'): o['beat']=1
        for i,x in enumerate(sc): 
            if x['id'] in [y['id'] for y in sc[:i]]: x['id']+='2'
        os.makedirs(R+'/out',exist_ok=True); json.dump(o,open(f"{R}/out/{o['id']}.json",'w',encoding='utf-8'),ensure_ascii=False,indent=1); json.dump(sorted(os.path.basename(f)[:-5] for f in glob.glob(R+'/out/*.json')),open(R+'/index.json','w')); print('NEW',o['id'],o['title']); [print('  ',x['ro']) for x in sc]; return True
if __name__=='__main__': main()
