"""Renderiza un video gastronómico según un plan JSON (ver SKILL.md).
Uso: python3 -I render.py plan.json salida.mp4 [--stills t1 t2 ...]
Necesita: fonts/Poppins-Black.ttf, emoji/<codigo>.png (Apple 160px), sfx/*.wav en la carpeta de trabajo (ver setup.sh)."""
import sys, json, subprocess, wave, numpy as np
from PIL import Image, ImageDraw, ImageFont
W,H=1080,1920
WHITE=(255,255,255); YEL=(255,229,143)   # amarillo pastel (no amarillo fuerte)
DARK=(28,26,46)
FONT='fonts/Poppins-Black.ttf'
TRACK=-1
def text_line(txt,col,size):
    f=ImageFont.truetype(FONT,size)
    ws=[f.getlength(c)+TRACK+(size*0.10 if c==' ' else 0) for c in txt]; tw=int(sum(ws))+30
    asc,desc=f.getmetrics(); th=asc+desc+30
    def draw(fill,stroke,off=(0,0)):
        im=Image.new('RGBA',(tw,th),(0,0,0,0));d=ImageDraw.Draw(im);x=15
        for c,w in zip(txt,ws):
            d.text((x+off[0],10+off[1]),c,font=f,fill=fill,stroke_width=stroke,stroke_fill=fill);x+=w
        return im
    out=Image.alpha_composite(Image.alpha_composite(draw(DARK+(255,),3,(2,5)),draw(DARK+(255,),3)),draw(col+(255,),0))
    return out.crop(out.getbbox())
def block(em,lines):
    ims=[text_line(txt,YEL if c=='y' else WHITE,size) for txt,c,size in lines]
    if em:
        es=[Image.open(f'emoji/{c}.png').convert('RGBA').resize((58,58),Image.LANCZOS) for c in em]
        row=Image.new('RGBA',(len(es)*64-6,58),(0,0,0,0))
        for i,e in enumerate(es): row.alpha_composite(e,(i*64,0))
        ims=[row]+ims
    gap=-2;extra=8 if em else 0
    w=max(i.width for i in ims);h=sum(i.height for i in ims)+gap*(len(ims)-1)+extra
    out=Image.new('RGBA',(w,h),(0,0,0,0));y=0
    for k,i in enumerate(ims):
        out.alpha_composite(i,((w-i.width)//2,y));y+=i.height+gap+(extra if k==0 else 0)
    return out
def main():
    plan=json.load(open(sys.argv[1]));out=sys.argv[2]
    src=plan['video'];dur=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',src]))
    L=[]
    for b in plan['textos']:
        im=block(b.get('emojis',[]),b['lineas']);can=Image.new('RGBA',(W,H),(0,0,0,0))
        can.alpha_composite(im,((W-im.width)//2,int(b['y']*H-im.height/2)));L.append((b['ini'],b['fin'],can))
    if '--stills' in sys.argv:
        for t in map(float,sys.argv[sys.argv.index('--stills')+1:]):
            ov=[c for s,e,c in L if s<=t<e]
            subprocess.run(['ffmpeg','-v','error','-y','-ss',str(t),'-i',src,'-frames:v','1','-vf','scale=1080:1920','still_bg.png'])
            bg=Image.open('still_bg.png').convert('RGBA')
            for c in ov: bg.alpha_composite(c)
            bg.convert('RGB').resize((540,960)).save(f'still_{t}.jpg')
        return
    # pista de efectos
    SR=44100;mix=np.zeros(int(SR*(dur+1)))
    for s in plan.get('sonidos',[]):
        w=wave.open(f"sfx/{s['sfx']}.wav");x=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768*s.get('vol',0.15)
        i=int(s['t']*SR);mix[i:i+len(x)]+=x[:len(mix)-i]
    mix=mix[:int(SR*dur)]
    w=wave.open('sfx_track.wav','w');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR)
    w.writeframes((np.clip(np.stack([mix,mix],1),-1,1)*32767).astype(np.int16).tobytes());w.close()
    args=['ffmpeg','-v','error','-y','-i',src]
    for i,(s,e,c) in enumerate(L): c.save(f'ov_{i}.png');args+=['-i',f'ov_{i}.png']
    args+=['-i','sfx_track.wav']
    fc='[0:v]scale=1080:1920,setsar=1,format=yuv420p[v0];'
    for i,(s,e,c) in enumerate(L): fc+=f"[v{i}][{i+1}:v]overlay=0:0:enable='between(t,{s},{e-0.001})'[v{i+1}];"
    n=len(L);fc+=f'[v{n}]format=yuv420p[v];[0:a][{n+1}:a]amix=inputs=2:duration=first:normalize=0[a]'
    args+=['-filter_complex',fc,'-map','[v]','-map','[a]','-c:v','libx264','-preset','medium','-crf','18','-pix_fmt','yuv420p',
           '-c:a','aac','-b:a','192k','-movflags','+faststart',out]
    sys.exit(subprocess.run(args).returncode)
main()
