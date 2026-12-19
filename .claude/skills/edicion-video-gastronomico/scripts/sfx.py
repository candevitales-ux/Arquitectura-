"""Genera la biblioteca de efectos de sonido (sintetizados, sin derechos de terceros).
Uso: python3 -I sfx.py <carpeta_salida>"""
import numpy as np, wave, sys, os
SR=44100
OUT=sys.argv[1] if len(sys.argv)>1 else 'sfx'
os.makedirs(OUT,exist_ok=True)
rng=np.random.default_rng(7)
def save(n,x):
    x=x/(np.abs(x).max()+1e-9)*0.9
    w=wave.open(f'{OUT}/{n}.wav','w');w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR)
    w.writeframes((x*32767).astype(np.int16).tobytes());w.close()
def t(d): return np.arange(int(SR*d))/SR
def hp(x,a=0.95):
    y=np.zeros_like(x);p=0;px=0
    for i,v in enumerate(x): p=a*(p+v-px);px=v;y[i]=p
    return y
def lp(x,a):
    y=np.zeros_like(x);p=0
    for i,v in enumerate(x): p+=a*(v-p);y[i]=p
    return y
# blip tonal tipo marimba (el sonido base para textos)
def blip(f0,d=0.35):
    tt=t(d)
    x=np.sin(2*np.pi*f0*tt)*np.exp(-tt/0.09)+0.35*np.sin(2*np.pi*f0*4.0*tt)*np.exp(-tt/0.02)+0.15*np.sin(2*np.pi*f0*2*tt)*np.exp(-tt/0.05)
    return x*(1-np.exp(-tt/0.003))
save('blip',blip(880))
b2=np.zeros(int(SR*0.5));a=blip(784);b2[:len(a)]+=a;o=int(SR*0.09);c2=blip(1175);b2[o:o+len(c2)]+=c2*0.8
save('blip2',b2)
# whoosh suave
d=0.45;tt=t(d);n=rng.standard_normal(len(tt));env=np.sin(np.pi*(tt/d)**0.7)**2;cut=0.03+0.25*env
y=np.zeros_like(n);p=0
for i,v in enumerate(n): p+=cut[i]*(v-p);y[i]=p
save('whoosh',hp(y,0.97)*env)
# campanita / ding
d=0.9;tt=t(d);x=np.zeros_like(tt)
for k,(fq,st) in enumerate([(1568,0),(2093,0.06),(2637,0.12),(3136,0.18)]):
    m=tt>=st;u=tt[m]-st
    x[m]+=np.sin(2*np.pi*fq*u)*np.exp(-u/0.25)*(0.9-0.12*k)+0.3*np.sin(2*np.pi*fq*2.01*u)*np.exp(-u/0.1)
save('ding',x)
# chisporroteo de parrilla
d=1.6;tt=t(d);n=hp(rng.standard_normal(len(tt)),0.6)
cr=np.zeros_like(tt);idx=rng.integers(0,len(tt),220);cr[idx]=rng.uniform(0.3,1,220)
cr=np.convolve(cr,np.exp(-np.arange(200)/25),'same')
env=np.minimum(1,tt/0.15)*np.minimum(1,(d-tt)/0.5)
save('sizzle',(n*0.25+cr*0.8*rng.standard_normal(len(tt)))*env)
# chapoteo de agua
d=0.6;tt=t(d);n=rng.standard_normal(len(tt));sp=lp(n,0.35)*np.exp(-tt/0.12);bl=np.zeros_like(tt)
for st,f0 in [(0,500),(0.07,700),(0.15,600)]:
    m=tt>=st;u=tt[m]-st;f=f0*(1+3*u);bl[m]+=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-u/0.04)
save('splash',hp(sp,0.9)*0.8+bl*0.5)
# "mensaje enviado"
d=0.35;tt=t(d);f=np.linspace(400,1800,len(tt))
save('send',np.sin(2*np.pi*np.cumsum(f)/SR)*np.sin(np.pi*tt/d)**2*0.6+hp(rng.standard_normal(len(tt)),0.9)*np.sin(np.pi*tt/d)**2*0.25)
