"""writer.py [want]: tops up backlog/ with new fact-checked episodes (Google Gemini free tier, key in GEMINI_API_KEY).
Facts may come only from Wikipedia text that is downloaded first; a second pass must quote that text for every scene."""
import json,os,re,sys,time,glob,urllib.request,urllib.parse
from validate import check,OBJ
from winner import hint,title_problem
CHANNEL='UCZnNS4_x7-0QhiVN_TTy65Q'
KEY=os.environ.get('GEMINI_API_KEY','').strip(); API='https://generativelanguage.googleapis.com/v1beta/'; UA={'User-Agent':'facts-video-writer/1.0'}
def http(u,body=None,h={}):
    r=urllib.request.Request(u,json.dumps(body).encode() if body else None,{**UA,**h,'Content-Type':'application/json'})
    with urllib.request.urlopen(r,timeout=180) as f: return json.load(f)
def models():
    M=[m['name'] for m in http(API+'models?pageSize=200',h={'x-goog-api-key':KEY})['models'] if 'generateContent' in m.get('supportedGenerationMethods',[])]
    v=lambda n:[float(x) for x in re.findall(r'gemini-(\d+(?:\.\d+)?)',n)]; f=[m for m in M if re.fullmatch(r'models/gemini-[\d.]+-flash(-lite)?',m)]
    f.sort(key=lambda n:-v(n)[0]); return [m for m in f if 'lite' not in m][:5]+[m for m in f if 'lite' in m][:2]
MODELS=[]
def ask(prompt,temp=.7):
    global MODELS
    MODELS=MODELS or models(); last=None
    for k in range(3):
        for m in list(MODELS):
            try:
                j=http(API+m+':generateContent',dict(contents=[dict(role='user',parts=[dict(text=prompt)])],generationConfig=dict(temperature=temp,responseMimeType='application/json')),{'x-goog-api-key':KEY})
                t=''.join(p.get('text','') for p in j['candidates'][0]['content']['parts'] if not p.get('thought')); return json.loads(re.sub(r'^```(json)?|```$','',t.strip()))
            except Exception as e:
                c=getattr(e,'code',None); b=e.read().decode('utf-8','replace') if c else ''; q=sorted(set(re.findall(r'"quotaId":\s*"([^"]+)"',b)))
                last=f'{m} {type(e).__name__} {c or ""} {" ".join(q)}'; print('model retry',last)
                if m in MODELS: MODELS.remove(m)          # gone (404) or out of quota for today: drop it; busy or slow: try it last
                if c!=404 and not any('PerDay' in x for x in q): MODELS.append(m)
                time.sleep(6)
        if not MODELS: break
        time.sleep(45)
    raise SystemExit('Gemini not answering: '+str(last))
def wiki(t):
    q=urllib.parse.urlencode(dict(action='query',prop='extracts',explaintext=1,redirects=1,format='json',titles=t)); p=list(http('https://en.wikipedia.org/w/api.php?'+q)['query']['pages'].values())[0]; x=p.get('extract','')
    return (p.get('title',t),x[:26000]) if len(x)>1500 else None
norm=lambda s:re.sub(r'[^a-z0-9]+',' ',s.lower()).strip()
GUIDE='''Scene types and their fields ("text" is always needed, only these fields exist):
compare: items = 2-5 of {obj,label,size_m} ordered small to large (true size in metres), env. All planets or no planets.
stack: obj, count 2-30, target (optional obj), label. | ocean: obj, action drop|float, label. | dive: obj, from_m, to_m (0-11000).
space: main (a planet word), action spin|stop|fast|shrink|grow|approach|recede|collide|orbit, second (obj, needed for approach recede collide orbit), state (only main=earth: frozen|burnt|dry|dark|flooded), label, counter.
city: effect calm|float|flood|freeze|dark|wind|quake|meteor|heat, counter. | zoomout: obj, counter (camera flies from the object out to space). | core: obj, counter (object falls through a cut-open Earth).
hero: obj, env day|desert|snow|night|sunset, motion turn|grow|shrink|drop|fly|launch|shake|walk, count 1-12, label, counter. | finger: obj, label (object pressing on a fingertip = pressure).
counter = {"from":0,"to":number,"unit":"km"}. label = max 16 latin characters such as "828 m".
obj words, nothing else exists: '''+', '.join(sorted(OBJ))
def main():
    hint(CHANNEL)
    want=int(sys.argv[1]) if len(sys.argv)>1 else 1
    if not KEY: print('no GEMINI_API_KEY, writer skipped'); return
    old=[json.load(open(f,encoding='utf-8')) for f in sorted(glob.glob('backlog/*.json'))]; used=[o['title']+' ['+o['id'][3:]+']' for o in old]; ex=json.dumps({k:v for k,v in old[1].items() if k!='id'},ensure_ascii=False); made=0
    ideas=ask(f'''You plan viral Urdu 3D fact shorts (what if / how big / how far / record facts about space, Earth, oceans, animals, buildings, physics). Never: religion, politics, war, crime, living people, medicine, money advice.
Already made. Never use the same main subject and question again (an idea about blue whale weight is a repeat of 'blue-whale'): {json.dumps(used)}
Every scene can only show these objects: {', '.join(sorted(OBJ))}.
Give 8 new ideas that would make anyone stop scrolling. Choose ideas whose facts and numbers are written in the Wikipedia articles you name. {hint(CHANNEL)}JSON list of {{"idea":"...","wikipedia":["exact English Wikipedia article title", "second title"]}}.''',1.0)
    for it in ideas:
        if made>=want: break
        print('IDEA',it.get('idea') if isinstance(it,dict) else it)
        try:
            src=[w for w in (wiki(t) for t in it['wikipedia'][:3]) if w]
            if len(src)<2: print('skip, sources missing:',it['idea']); continue
            text='\n\n'.join(f'### {t}\n{x}' for t,x in src); errs=''
            for tr in range(3):
                E=ask(f'''Write one Urdu short video episode about: {it['idea']}
Use ONLY facts stated in the SOURCE TEXT below, or simple arithmetic on them. Simple spoken Pakistani Urdu, short exciting sentences, Urdu script, every number spelled out in Urdu words, no English letters in "text". First scene is a hook question or shock (max 16 words). 5-6 scenes, 60-110 words in total. Last scene ends with a surprise. The picture of each scene must match its sentence.{hint(CHANNEL)}Before writing, pick 4-5 sentences with numbers from the SOURCE TEXT and build one scene on each; a checker will demand the exact source sentence for every scene, so add nothing from memory. Keep exact values (99.9 is not 99). In space scenes approach, recede, collide and orbit always need "second". Counter numbers and units must be the ones spoken in that scene.
{GUIDE}
Fields: title (Roman Urdu, 10-88 characters, with 1-2 emoji), caption (2 lines of Urdu, the second one a question to viewers), hashtags (one string, 4-5 tags), key (list of important Urdu words that occur in the text), scenes.
Example of a perfect episode: {ex}
{errs}
Return one JSON object.
SOURCE TEXT:
{text}''',.7)
                n=1+max(int(re.match(r'\d+',os.path.basename(f)).group()) for f in glob.glob('backlog/*.json')); E['id']=f"{n:02d}-"+re.sub(r'[^a-z0-9]+','-',it['wikipedia'][0].lower()).strip('-')[:36]; E['sources']=['https://en.wikipedia.org/wiki/'+urllib.parse.quote(t.replace(' ','_')) for t,_ in src]
                r=check(E); tp=title_problem(E.get('title') or ''); r=list(r or [])+([tp] if tp else [])
                if r: errs='Fix these problems of your last try: '+'; '.join(r); print(tr,errs); continue
                V=ask(f'''You are a strict fact checker and Urdu editor. For every scene of this script decide if each claim is supported by the SOURCE TEXT. Also check labels, counters and size_m.
JSON: {{"scenes":[{{"scene":1,"ok":true,"kind":"fact|arithmetic|question|opinion","quote":"exact words copied from the source that prove it (for arithmetic: the numbers used)","problem":""}}],"urdu_score":1-10,"hook_score":1-10,"urdu_problem":""}}
SCRIPT: {json.dumps(E['scenes'],ensure_ascii=False)}
SOURCE TEXT:
{text}''',0); nt=norm(text); bad=[]; vs=V['scenes']
                if len(vs)<len(E['scenes']): bad.append('not every scene was checked')
                for v in vs:
                    q=norm(v.get('quote','')); 
                    if not v.get('ok'): bad.append(f"scene {v.get('scene')}: {v.get('problem')}")
                    elif v.get('kind')=='fact' and not(len(q)>12 and q in nt): bad.append(f"scene {v.get('scene')}: no exact proof in the source")
                if min(V.get('urdu_score',0),V.get('hook_score',0))<8: bad.append(f"Urdu {V.get('urdu_score')} hook {V.get('hook_score')}: {V.get('urdu_problem')}")
                if bad: errs='Fix these problems of your last try: '+'; '.join(bad); print(tr,errs); continue
                E['written_by']='gemini'; json.dump(E,open(f"backlog/{E['id']}.json",'w',encoding='utf-8'),ensure_ascii=False,indent=1); made+=1; print('NEW',E['id'],E['title']); break
        except (KeyError,TypeError,AttributeError,ValueError,OSError) as x: print('idea failed',repr(x))
    print('written',made)
if __name__=='__main__': main()
