import json,math,os,sys
W=dict(city=10,ocean=7,dive=7); S=json.load(open('work/scenes.json',encoding='utf-8'))['scenes']; M=[]
for i,s in enumerate(S):
    n=max(1,min(4,math.ceil(s['dur']*24*W.get(s['type'],5)/750))); M+=[dict(scene=i,part=f'{k}/{n}',name=f'{i}-{k}') for k in range(n)]
print('matrix='+json.dumps(dict(include=M)),file=open(os.environ.get('GITHUB_OUTPUT','/dev/stdout'),'a')); print(len(M),'render jobs')
