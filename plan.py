"""plan.py : chooses today's episode and splits its scenes into render jobs. Prints GitHub outputs."""
import glob,json,math,os,sys,time
ev=os.environ.get('EVENT',''); pick=os.environ.get('PICK','').strip(); out=open(os.environ.get('GITHUB_OUTPUT','/dev/stdout'),'a')
ready={os.path.basename(f)[:-5]:json.load(open(f,encoding='utf-8')) for f in glob.glob('ready/*.json')}
if ev=='schedule' and any(time.time()-r['created']<14*3600 for r in ready.values()): print('today is already done'); print('id=',file=out); sys.exit()
todo=[f for f in sorted(glob.glob('backlog/*.json')) if os.path.basename(f)[:-5] not in ready]
if pick: todo=[f for f in glob.glob('backlog/*.json') if os.path.basename(f)[:-5]==pick or os.path.basename(f).startswith(pick+'-')] or sys.exit('no such episode')
print(f'left={len(todo)}',file=out)
if not todo: print('id=',file=out); print('nothing left to render'); sys.exit()
print('id='+os.path.basename(todo[0])[:-5],file=out)
