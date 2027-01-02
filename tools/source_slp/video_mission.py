"""Petite video plein ecran avant une mission : dessin loader.dds de MoT, fondu noir au debut et a la fin. Meme format que les cinematiques d'Alekhine (Theora 1600 x 900, 30 images/s, piste son Vorbis).
python3 video_mission.py <Alekhine's Gun> <MoT> <niveau MoT> <niveau AG> [secondes]   -> Levels\\<niveau AG>\\Intro.ogg"""
import sys,os,subprocess,numpy as np
from PIL import Image
A,M,n,m=sys.argv[1:5]; s=(float(sys.argv[5]) if len(sys.argv)>5 else 6.)+1   # + 1 s de noir au debut : le jeu avale le tout debut de la video
q=Image.open(M+'/Levels/'+n+'/loader.dds').convert('RGB'); a=np.asarray(q.convert('L')); W=int(np.where(a.max(0)>40)[0].max())+1; q=q.crop((0,0,W,q.size[1]))
h=round(q.size[1]*1600/W); q=q.resize((1600,h),Image.LANCZOS); L=np.asarray(q.convert('L')); y=np.where(L.max(1)>40)[0]; t=max(0,min(h-900,(int(y.min())+int(y.max()))//2-450)); print('dessin utile',y.min(),y.max(),'garde',t,t+900); q.crop((0,t,1600,t+900)).save('/tmp/v_%s.png'%m)
subprocess.check_call(['ffmpeg','-v','error','-y','-loop','1','-framerate','30','-t',str(s),'-i','/tmp/v_%s.png'%m,'-f','lavfi','-t',str(s),'-i','anullsrc=r=44100:cl=stereo','-vf','fade=t=in:st=1:d=1,fade=t=out:st=%g:d=1,format=yuv420p'%(s-1),'-c:v','libtheora','-q:v','9','-c:a','libvorbis','-q:a','3','/tmp/%s.ogg'%m])
open(A+'/Levels/'+m+'/Intro.ogg','wb').write(open('/tmp/%s.ogg'%m,'rb').read()); print(os.path.getsize('/tmp/%s.ogg'%m))
