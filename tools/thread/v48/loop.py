import numpy as np, subprocess
exec(open('synth.py').read().split('D=24')[0])
bt=60/72; BARS=8; L=int(round(BARS*4*bt*SR))
rng=np.random.default_rng(11)
import builtins
def render():
    n=L+int(4*SR); b=np.zeros(n); drum=np.zeros(n)
    prog=[[50,57,60,65],[48,55,59,64],[45,52,55,60],[47,50,57,62]]
    for bar in range(BARS):
        ch=prog[bar%4]; t0=bar*4*bt
        for k,c in enumerate(ch): place(b,piano(c,bt*3.6,.25,.4),t0+k*.025+.03*rng.random())
        place(b,piano(ch[0]-12,bt*3.5,.35,.3),t0)
        for q in range(4):
            if q in (0,2):
                m=int(.35*SR); t=np.arange(m)/SR; kick=np.sin(2*np.pi*(48+60*np.exp(-t*30))*t)*np.exp(-t*9); place(drum,kick*.5,t0+q*bt+(0 if q==0 else .02))
            if q in (1,3):
                m=int(.25*SR); t=np.arange(m)/SR; place(drum,lp(rng.standard_normal(m),2500)*np.exp(-t*22)*.18,t0+q*bt+.03)
            for e in (0,.5):
                m=int(.05*SR); place(drum,hp(rng.standard_normal(m),7000)*np.exp(-np.arange(m)/SR*90)*.05,t0+(q+e)*bt+(.06 if e else 0))
        mel=[[(0,72,1),(1.5,74,.5),(2,76,1.5)],[(0.5,74,1),(2,71,2)],[(0,69,1),(1,72,1),(2,71,2)],[(0.5,67,1.5),(2.5,69,1)]][bar%4] if bar>=4 else ([(0,72,1),(1.5,74,.5),(2,76,1.5)] if bar%2==0 else [(0.5,74,1),(2,71,2)])
        for s,m,l in mel: place(b,piano(m,l*bt,.2,.4),t0+s*bt)
    b=reverb(lp(b,2600),1.6,.25)
    crack=np.zeros(n); idx=rng.integers(0,n,int(n/SR*8)); crack[idx]=rng.standard_normal(len(idx))*.12
    crack=hp(crack,1500)+lp(rng.standard_normal(n),1200)*.006
    return b+drum+crack
x=render()
y=x[:L].copy(); tail=x[L:]; y[:len(tail)]+=tail     # fold tail: seamless circular loop
y=y/np.max(np.abs(y))*.6
full=np.tile(y,3)[:int(2*L+SR)]                       # periodic; player loops [0.5L,1.5L]
st=np.stack([full,np.roll(full,int(.012*SR))*.96],1)
subprocess.run(['ffmpeg','-y','-loglevel','error','-f','s16le','-ar',str(SR),'-ac','2','-i','-','-af','volume=0dB','-b:a','112k','lofi-study.mp3'],input=(st*32767).astype(np.int16).tobytes(),check=True)
print('L sec',L/SR)
