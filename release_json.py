import hashlib,json,os,subprocess,sys,time
i,repo=sys.argv[1:3]; E=json.load(open(f'backlog/{i}.json',encoding='utf-8')); h=lambda p:hashlib.sha256(open(p,'rb').read()).hexdigest(); b=f'https://github.com/{repo}/releases/download/{i}/'
d=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f'{i}.mp4']))
json.dump(dict(id=i,title=E['title'],caption=E['caption'],hashtags=E['hashtags'],sources=E['sources'],duration=round(d,2),video=b+i+'.mp4',video_sha256=h(f'{i}.mp4'),cover=b+i+'-cover.jpg',cover_sha256=h(f'{i}-cover.jpg'),created=int(time.time())),open(f'ready/{i}.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
