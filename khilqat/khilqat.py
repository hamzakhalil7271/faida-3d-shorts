"""khilqat.py : writes ONE new Khilqat 3D script into khilqat/out/ when the stock of hamzakhalil7271/khilqat-3d-shorts is low.
Facts only from Wikipedia text that is downloaded first and quoted by a second pass. The Quran part is never written by AI: it is copied from kits.json."""
import glob,json,os,random,re,sys,unicodedata,urllib.parse
R=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(R,'..'))
from writer import ask,http,wiki,norm,KEY
K=json.load(open(R+'/kits.json',encoding='utf-8')); REPO='https://api.github.com/repos/hamzakhalil7271/khilqat-3d-shorts/contents/'; H={'Authorization':'Bearer '+os.environ['GH_TOKEN']} if os.environ.get('GH_TOKEN') else {}
UR=re.compile(r'^[\u0600-\u06FF\s،۔؟!\u200c]+$'); RO=re.compile(r"^[A-Za-z',.!?\s-]+$")
ENDS=[('سوچیں، اتنی مکمل تخلیق، کس نے بنائی؟','Sochein, itni mukammal takhleeq, kis ne banayi?'),('سوچیں، یہ سارا کمال، خود بخود کیسے ہو سکتا ہے؟','Sochein, ye saara kamaal, khud bakhud kaise ho sakta hai?'),('سوچیں، اس باریک کاریگری کے پیچھے، کون ہے؟','Sochein, is bareek kaarigari ke peechhe, kaun hai?'),('سوچیں، کیا آپ نے پہلے کبھی، اس پر غور کیا تھا؟','Sochein, kya aap ne pehle kabhi, is par ghaur kiya tha?'),('سوچیں، یہ سب، کس کی قدرت ہے؟','Sochein, ye sab, kis ki qudrat hai?'),
('سوچیں، یہ حکمت، کہاں سے آئی؟','Sochein, ye hikmat, kahan se aayi?'),
('سوچیں، اتنا باریک نظام، کون چلا رہا ہے؟','Sochein, itna bareek nizaam, kaun chala raha hai?'),
('سوچیں، ایسی اور کتنی نشانیاں، ہمارے ارد گرد ہیں؟','Sochein, aisi aur kitni nishaaniyan, hamare ird gird hain?'),
('سوچیں، یہ جان کر، آپ کے دل میں کیا آیا؟','Sochein, ye jaan kar, aap ke dil mein kya aaya?'),
('سوچیں، اس کا ہر حصہ، کتنے حساب سے بنا ہے؟','Sochein, is ka har hissa, kitne hisaab se bana hai?'),
('سوچیں، کیا کوئی انسان، ایسی چیز بنا سکتا ہے؟','Sochein, kya koi insaan, aisi cheez bana sakta hai?'),
('سوچیں، ہم روز، کتنے معجزے دیکھ کر گزر جاتے ہیں؟','Sochein, hum roz, kitne mojze dekh kar guzar jaate hain?'),
('سوچیں، جس نے یہ بنایا، وہ کتنا عظیم ہے؟','Sochein, jis ne ye banaya, wo kitna azeem hai?'),
('سوچیں، یہ بات، آپ کس کو بتائیں گے؟','Sochein, ye baat, aap kis ko batayein ge?'),
('سوچیں، اتنی خوبصورت ترتیب، کس نے رکھی؟','Sochein, itni khoobsurat tarteeb, kis ne rakhi?')]
MARK=str.maketrans({',':'،','.':'۔','?':'؟',';':'،','-':'\u200c','‘':None,'’':None,"'":None,'"':None,'“':None,'”':None})
def clean(a,b):
    """same letters, only punctuation and invisible characters made uniform"""
    a=''.join(c for c in unicodedata.normalize('NFKC',a) if c=='\u200c' or unicodedata.category(c)!='Cf').translate(MARK)
    b=''.join(c for c in unicodedata.normalize('NFKD',b.replace('’',"'").replace('‘',"'").replace('۔','.').replace('،',',').replace('؟','?')) if unicodedata.category(c) not in('Cf','Mn'))
    return a.strip('\u200c'),b
def line(x,hook=False):
    """word pairs [["یہ","ye"],...] -> ur, ro with the same number of words; returns None when unusable"""
    u,r=[],[]
    for p in x.get('words') or []:
        if isinstance(p,dict): p=[p.get('ur'),p.get('ro')]
        if not isinstance(p,list) or len(p)!=2: return print('  bad word pair:',p)
        a,b=clean(*(' '.join(str(q or '').split()) for q in p))
        if not a or not b or b in ',.!?': continue
        if len(a.split())!=len(b.split()): a=a.replace(' ','\u200c'); b=b.replace(' ','-')
        u.append(a); r.append(b)
    u,r=' '.join(u),' '.join(r); r=r[:1].upper()+r[1:]
    if not UR.match(u) or re.search(r'[\u0660-\u0669\u06F0-\u06F9]',u) or not RO.match(r): return print('  bad letters:',r,'|',ascii(''.join(sorted({c for c in u if not UR.match(c)}|{c for c in r if not RO.match(c)}))),'|',u)
    if not 5<=len(r.split())<=22: return print('  bad length:',r)
    if hook and re.search(r'[?؟]',u+r): return print('  hook is a question:',r)
    if re.search(r'\b(allah|quran|khuda|rab|islam|surah|hadees|nabi)\b',r.lower()): return print('  religion:',r)
    return dict(ur=u,ro=r)
def proven(q,src):
    """returns the real source words behind the quote (small slips allowed, numbers must match), or None"""
    q=norm(q).split(); n=len(q); W=src[1]
    if n<4: return None
    Q=set(q); w=n+3; best=(0,0)
    for a in range(max(1,len(W)-n+1)):
        if W[a] in Q: best=max(best,(len(Q&set(W[a:a+w])),a))
    c,a=best; P=W[max(0,a-12):a+w+12]
    return ' '.join(P) if c>=.8*len(Q) and all(x in P for x in Q if x.isdigit()) else None
def obj(x,key='lines'):
    while isinstance(x,list) and len(x)==1 and isinstance(x[0],(dict,list)): x=x[0]
    return x if isinstance(x,dict) else {key:x}
def main():
    ls=lambda p:[x['name'] for x in http(REPO+p,h=H)]
    top=set(ls('topics')); ready={x[:-5] for x in ls('ready') if x.endswith('.json')}; out=[json.load(open(f,encoding='utf-8')) for f in sorted(glob.glob(R+'/out/*.json'))]; ids={o['id'] for o in out}
    left=len((top|ids)-ready); print('stock',left)
    auto=[i for i in top|ids if i not in ready and i[0]=='a']; print('automatic reserve',len(auto))
    if len(auto)>=int(os.environ.get('TARGET','6')): print('enough stock'); return
    if not KEY: sys.exit('no GEMINI_API_KEY')
    cnt={s:sum(o['subject']==s for o in out) for s in K}; last=[o['subject'] for o in out[-12:]]; order=sorted((s for s in K if s not in last),key=lambda s:(cnt[s],random.random()))
    ok=False
    for s in order[:3]:
        try: ok=bool(write(s,out))
        except (KeyError,TypeError,AttributeError,ValueError,OSError) as x: print('failed',s,repr(x))
        except SystemExit as x: print(x); break
        if ok: break
    if not ok and left<10: sys.exit('Khilqat 3D: stock is low and no new script could be written')
def write(s,out):
    k=K[s]; src=[w for w in (wiki(t) for t in random.sample(k['wiki'],min(2,len(k['wiki'])))) if w]
    if not src: return print('no source',s)
    text='\n\n'.join(f'### {t}\n{x}' for t,x in src); nt=(0,norm(text).split()); used=k['used']+[x['ro'] for o in out if o['subject']==s for x in o['scenes'] if x['id'] not in('ayat','end')]
    for tr in range(3):
        E=obj(ask(f'''Write lines for a 25 second 3D short in simple, natural, spoken Pakistani Urdu about: {s}. Viewers should be amazed by TRUE facts.
Use ONLY facts stated in the SOURCE TEXT, no exaggeration. Do not repeat these facts, already used: {json.dumps(used[-60:])}
Nothing about religion, God, evolution, sex, killing, hunting, disease or medicine.
Give 3 different "hooks" (the most surprising facts, each one short full exclamation of 7-14 words that names the subject; a statement, never a question) and 6 different "facts" (each one full simple sentence of 8-18 words, one fact only).
Every line must be clear and not misleading when heard alone: say whose temperature, size, age, speed and so on is meant.
"words" is the line as a list of pairs, one pair for every single Urdu word: [Urdu script word, the same word in Roman Urdu]. Keep commas and the final mark attached to the word in both. Numbers are written as words, never digits. No English letters in the Urdu half.
Each fact has "shot": the picture that fits it, one of {json.dumps(k['shots'])}. Use every picture at least once.
"tag": text on screen for that fact, 3-20 characters, capital Roman Urdu or number, such as "12 GHANTE", or "".
"quote": the exact English words copied from the SOURCE TEXT (6-25 words) that prove the line.
"key": 6-12 important Roman Urdu words.
JSON example: {{"hooks":[{{"words":[["اونٹ","Oont"],["اپنے","apne"],["کوہان","kohaan"],["میں","mein"],["پانی","paani"],["نہیں","nahi"],["رکھتا!","rakhta!"]],"quote":"..."}}],"facts":[{{"words":[["اس","Is"],["میں","mein"],["چربی","charbi"],["ہوتی","hoti"],["ہے۔","hai."]],"shot":"fat","tag":"CHARBI","quote":"..."}}],"key":["kohaan","charbi"]}}
SOURCE TEXT:
{text}''',.8))
        L={}
        for kind in('hooks','facts'):
            for n,x in enumerate(E.get(kind) or []):
                l=line(x,kind=='hooks') if isinstance(x,dict) else None
                if not l: continue
                pr=proven(str(x.get('quote','')),nt)
                if not pr: print('  no proof:',l['ro'],'|',x.get('quote')); continue
                if kind=='facts' and x.get('shot') not in k['shots']: continue
                t=str(x.get('tag') or '').upper(); L[kind[0]+str(n+1)]=dict(l,shot=x.get('shot'),tag=t if re.fullmatch(r'[A-Z0-9 +%.,/-]{3,20}',t) else '',quote=pr)
        if not any(a[0]=='h' for a in L) or sum(a[0]=='f' for a in L)<3: print(tr,s,'too few usable lines',list(L)); continue
        V=obj(ask(f'''You are a strict fact checker and native Urdu editor. Judge every line by itself.
ok=true only if: the English proof fully supports the Urdu line with no exaggeration or wrong number; ur and ro say the same; the Urdu is correct, natural and easy to understand; the tag (if any) is true; it does not repeat one of these, also not in other words: {json.dumps(used[-60:])}.
ok=false also when a listener who does not know the source would misunderstand the line (for example body temperature that sounds like the weather), or when the "picture" shown with it clearly contradicts the words.
Return JSON with one entry for EVERY id, no id left out: {{"lines":[{{"id":"h1","ok":true,"score":1-10,"problem":""}}]}}. score = how surprising and well said.
IDS: {json.dumps(list(L))}
LINES: {json.dumps({a:dict(ur=x['ur'],ro=x['ro'],tag=x['tag'],picture=k['shots'].get(x['shot'],''),proof=x['quote']) for a,x in L.items()},ensure_ascii=False)}''',0))
        good={}
        for v in V.get('lines') or []:
            if not isinstance(v,dict) or v.get('id') not in L: continue
            if v.get('ok') is True and float(v.get('score') or 0)>=6: good[v['id']]=float(v['score'])
            else: print('  rejected:',L[v['id']]['ro'],'|',v.get('score'),v.get('problem'))
        H_=sorted((a for a in good if a[0]=='h'),key=lambda a:-good[a]); F=[]; seen=set()
        for a in sorted((a for a in good if a[0]=='f'),key=lambda a:-good[a]):
            x=L[a]
            if H_ and L[H_[0]]['quote'][:40]==x['quote'][:40]: continue
            if x['shot'] in seen:
                if 'end' in seen or 'end' not in k['shots']: continue
                x['shot']='end'
            seen.add(x['shot']); F.append(x)
        F=F[:4]
        if not H_ or len(F)<3: print(tr,s,'too few checked lines',good); continue
        hk=L[H_[0]]; T=hk['ro']
        E=dict(title=T,caption=hk['ro']+' '+F[0]['ro'],hook=hk,facts=F,end=dict(zip(('ur','ro'),ENDS[len(out)%len(ENDS)])),key=E.get('key') if isinstance(E.get('key'),list) else [])
        n=1+max([int(o['id'][1:4]) for o in out] or [0]); B=k['base']; c=lambda x:{'ur':' '.join(x['ur'].split()),'ro':' '.join(x['ro'].split())}
        sc=[dict(id='hook',src=B+':hook',tag='',**c(E['hook']))]+[dict(id=x['shot'],src=B+':'+x['shot'],tag=x.get('tag',''),**c(x)) for x in E['facts']]+[dict(id='ayat',src=B+':ayat',**k['ayat']),dict(id='end',src=B+':end',tag='',**c(E['end']))]
        if any(x['shot']=='end' for x in E['facts']): sc[-1].update(src=B+':hook',id='end')
        o=dict(id=f"a{n:03d}-{s}",subject=s,title=E['title'],caption=[E['caption'],k['cap'],sc[-1]['ro']+' 👇'],hashtags='#khilqat3d '+' '.join(k['tags'])+' #quran #3danimation',sources=['https://en.wikipedia.org/wiki/'+urllib.parse.quote(t.replace(' ','_')) for t,_ in src]+k['quran'],scenes=sc,key=[str(x).lower() for x in E['key']][:14]+['allah','quran','kis'],buzz=k['buzz'],flip=n%2,by='gemini')
        if k.get('beat'): o['beat']=1
        for i,x in enumerate(sc): 
            if x['id'] in [y['id'] for y in sc[:i]]: x['id']+='2'
        os.makedirs(R+'/out',exist_ok=True); json.dump(o,open(f"{R}/out/{o['id']}.json",'w',encoding='utf-8'),ensure_ascii=False,indent=1); json.dump(sorted(os.path.basename(f)[:-5] for f in glob.glob(R+'/out/*.json')),open(R+'/index.json','w')); print('NEW',o['id'],o['title']); [print('  ',x['ro']) for x in sc]; return True
if __name__=='__main__': main()
