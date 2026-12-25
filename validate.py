"""validate.py ep.json ... : structure and style rules every episode must pass before it is rendered."""
import json,re,sys,glob,os
OBJ=set('person burj_khalifa eiffel_tower pyramid minar_e_pakistan mountain elephant trex blue_whale shark bird car bus airplane rocket house tree ship football ice_cube gold_coin volcano asteroid earth moon mars venus jupiter saturn sun black_hole'.split())
PL=set('earth moon mars venus jupiter saturn sun black_hole'.split()); ENV={'day','desert','snow','night','sunset','space'}
A=dict(space={'spin','stop','fast','shrink','grow','approach','recede','collide','orbit'},ocean={'drop','float'}); STATE={None,'normal','frozen','burnt','dry','dark','flooded'}
EFF={'calm','float','flood','freeze','dark','wind','quake','meteor','heat'}; MOT={'turn','grow','shrink','drop','fly','launch','shake','walk'}
KEYS=dict(compare={'items','env'},stack={'obj','count','target','label','env'},ocean={'obj','action','label','counter'},dive={'obj','from_m','to_m','label'},space={'main','state','second','action','label','second_label','counter'},city={'effect','label','counter'},zoomout={'obj','counter'},core={'obj','counter'},hero={'obj','env','motion','count','label','counter'},finger={'obj','label'})
def check(E):
    e=[]; ok=lambda c,m: None if c else e.append(m); num=lambda v: isinstance(v,(int,float)) and not isinstance(v,bool)
    try:
        ok(re.fullmatch(r'[a-z0-9][a-z0-9-]{3,48}',E['id']),'id must be a short lowercase slug'); ok(10<=len(E['title'])<=88,'title must be 10-88 characters'); ok(not re.search('[\u0600-\u06ff]',E['title']),'title must be Roman Urdu')
        ok(isinstance(E['caption'],list) and 1<=len(E['caption'])<=4 and all(isinstance(x,str) for x in E['caption']),'caption: 1-4 lines'); ok(3<=len(E['hashtags'].split())<=7 and all(re.fullmatch(r'#\w+',h) for h in E['hashtags'].split()),'hashtags: 3-7 tags, one string'); ok(isinstance(E['key'],list),'key: list of words')
        ok(len(E['sources'])>=1 and all(str(s).startswith('https://') for s in E['sources']),'sources needed'); S=E['scenes']; ok(5<=len(S)<=7,'5 to 7 scenes'); w=sum(len(s['text'].split()) for s in S); ok(50<=w<=125,f'total words {w}, must be 50-125')
        ok(len(S[0]['text'].split())<=16,'first line (hook) must be 16 words or fewer'); prev=None
        for i,s in enumerate(S,1):
            t=s['type']; p=f'scene {i}: '
            if t not in KEYS: e.append(p+'unknown type '+str(t)); continue
            x=set(s)-KEYS[t]-{'text','type'}; ok(not x,p+f'unknown fields {x}'); ok(4<=len(s['text'].split())<=28,p+'text must be 4-28 words'); ok(not re.search('[A-Za-z0-9]',s['text']),p+'text: Urdu words only, numbers spelled out')
            for k in('label','second_label'): ok(s.get(k) is None or (isinstance(s[k],str) and len(s[k])<=16 and not re.search('[\u0600-\u06ff]',s[k])),p+k+' max 16 latin characters')
            c=s.get('counter'); ok(c is None or (num(c.get('from',0)) and num(c.get('to')) and len(str(c.get('unit','')))<=9),p+'bad counter')
            for k in('obj','target','main','second'): ok(s.get(k) is None or s[k] in OBJ,p+f'unknown {k} {s.get(k)}')
            ok(s.get('env') in ENV|{None},p+'bad env')
            if t in('stack','ocean','dive','core','hero','finger','zoomout'): ok(s.get('obj') in OBJ,p+'obj missing')
            if t=='space': ok(s.get('main') in PL,p+'main must be a planet'); ok(s.get('action') in A['space'],p+'bad action'); ok(s.get('state') in STATE,p+'bad state'); ok(not s.get('state') or s['main']=='earth',p+'state only for earth'); ok(s.get('action') not in('approach','recede','collide','orbit') or s.get('second'),p+'second missing')
            if t=='ocean': ok(s.get('action','drop') in A['ocean'],p+'bad action')
            if t=='dive': ok(num(s.get('from_m')) and num(s.get('to_m')) and 0<=s['from_m']<s['to_m']<=11000,p+'bad depth')
            if t=='city': ok(s.get('effect') in EFF,p+'bad effect')
            if t=='hero': ok(s.get('motion') in MOT,p+'bad motion'); ok(num(s.get('count',1)) and 1<=s.get('count',1)<=12,p+'count 1-12')
            if t=='stack': ok(num(s.get('count')) and 2<=s['count']<=30,p+'count 2-30'); ok(s.get('obj') not in PL,p+'cannot stack planets')
            if t=='compare':
                I=s.get('items') or []; ok(2<=len(I)<=5,p+'2-5 items'); ok(all(q.get('obj') in OBJ for q in I),p+'unknown item'); n=sum(q.get('obj') in PL for q in I); ok(n in(0,len(I)),p+'do not mix planets with things'); ok(all(q.get('size_m') is None or (num(q['size_m']) and q['size_m']>0) for q in I),p+'bad size_m'); ok(all(len(str(q.get('label','')))<=16 for q in I),p+'item label too long')
            sig=json.dumps({k:v for k,v in s.items() if k!='text'},sort_keys=True); ok(sig!=prev,p+'same picture as the scene before'); prev=sig
    except (KeyError,TypeError,AttributeError,ValueError) as x: e.append(f'missing or wrong field: {x!r}')
    return e
if __name__=='__main__':
    bad=0
    for f in sys.argv[1:] or sorted(glob.glob('backlog/*.json')):
        r=check(json.load(open(f,encoding='utf-8'))); bad+=bool(r); [print(os.path.basename(f),x) for x in r]
    print('checked',len(sys.argv[1:] or glob.glob('backlog/*.json')),'bad',bad); sys.exit(bad>0)
