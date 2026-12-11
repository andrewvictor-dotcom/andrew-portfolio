import numpy as np, scipy.signal as ss, subprocess, sys
SR=44100; rng=np.random.default_rng(7)
def m2f(m): return 440*2**((m-69)/12)
def env(n,a,d):  # attack secs, exponential decay time
    t=np.arange(n)/SR; e=np.exp(-t/d); k=int(a*SR)
    if k>0: e[:k]*=np.linspace(0,1,k)
    return e
def piano(m,dur,vel=.5,bright=1.0):
    n=int((dur+3)*SR); t=np.arange(n)/SR; f=m2f(m); y=np.zeros(n)
    for h in range(1,9):
        fh=f*h*np.sqrt(1+0.0004*h*h)
        if fh>9000: break
        amp=(1/h**1.6)*(bright if h>2 else 1)
        y+=amp*np.sin(2*np.pi*fh*t+rng.random()*6)*np.exp(-t/(2.4/(h**.7)))
    e=env(n,.004,1e9); rel=int(dur*SR); 
    if rel<n: e[rel:]*=np.exp(-np.arange(n-rel)/SR/0.35)
    hammer=rng.standard_normal(n)*np.exp(-t/.004)*.05
    y=(y+hammer)*e*vel
    return y
def pad(ms,dur,vel=.2):
    n=int(dur*SR); t=np.arange(n)/SR; y=np.zeros(n)
    for m in ms:
        for det in (-.07,0,.07):
            f=m2f(m+det)
            y+=np.sin(2*np.pi*f*t+rng.random()*6)+.3*np.sin(4*np.pi*f*t)
    a=int(min(3,dur/3)*SR); e=np.ones(n); e[:a]=np.linspace(0,1,a)**2; e[-a:]=np.linspace(1,0,a)**2
    return y*e*vel/len(ms)/3
def guitar(m,dur,vel=.5):
    n=int((dur+2)*SR); f=m2f(m); N=int(SR/f)
    x=np.zeros(n); x[:N]=ss.lfilter([1],[1,-.5],rng.uniform(-1,1,N))
    a=np.zeros(N+2); a[0]=1; a[N]=-.4985; a[N+1]=-.4985
    y=ss.lfilter([1],a,x)
    rel=int(dur*SR); y[rel:]*=np.exp(-np.arange(n-rel)/SR/.25)
    return y*vel
def place(buf,sig,t):
    i=int(t*SR); j=min(len(buf),i+len(sig)); buf[i:j]+=sig[:j-i]
def reverb(x,size=2.8,wet=.35):
    n=int(size*SR); t=np.arange(n)/SR
    ir=rng.standard_normal(n)*np.exp(-t/(size/6)); ir=ss.lfilter(*ss.butter(1,4500/(SR/2)),ir)
    ir/=np.sqrt((ir**2).sum())
    w=ss.fftconvolve(x,ir)[:len(x)]
    return x*(1-wet)+w*wet*1.5
def lp(x,fc): return ss.lfilter(*ss.butter(2,fc/(SR/2)),x)
def hp(x,fc): return ss.lfilter(*ss.butter(2,fc/(SR/2),'high'),x)
def finish(x,name,dur):
    x=x[:int(dur*SR)]; f=int(2.5*SR); x[-f:]*=np.linspace(1,0,f)**1.5; x[:int(.05*SR)]*=np.linspace(0,1,int(.05*SR))
    x=x/np.max(np.abs(x))*.6
    st=np.stack([x,np.roll(x,int(.012*SR))*.96],1)
    raw=(st*32767).astype(np.int16).tobytes()
    subprocess.run(['ffmpeg','-y','-loglevel','error','-f','s16le','-ar',str(SR),'-ac','2','-i','-','-af','loudnorm=I=-20:TP=-2','-b:a','160k',name],input=raw,check=True)
D=24
# 1 soft solo piano: 3/4, slow, Gmaj7 - Dmaj7 sway, sparse melody (original)
def p1():
    b=np.zeros(int((D+4)*SR)); beat=60/66
    chords=[(43,[59,62,66]),(38,[57,61,66])]*4
    mel=[(0,78,2),(3,76,1),(4,74,1),(5,76,3),(9,81,2),(11,79,1),(12,78,3),(15,76,2),(18,74,2),(20,73,1),(21,74,3)]
    for bar,(bass,ch) in enumerate(chords):
        t0=bar*3*beat
        place(b,piano(bass,beat*2.6,.55,.6),t0)
        place(b,piano(bass+12,.8,.15,.5),t0+beat*0.02)
        for c in ch: place(b,piano(c,beat*1.8,.22,.6),t0+beat)
    for s,m,l in mel: place(b,piano(m,l*beat,.32,.7),s*beat)
    return reverb(lp(b,5000),3.2,.4)
# 2 lo-fi: muffled Rhodes-ish piano chords, soft kick/hat, vinyl crackle, 72bpm
def p2():
    b=np.zeros(int((D+4)*SR)); bt=60/72; drum=np.zeros_like(b)
    prog=[[50,57,60,65],[48,55,59,64],[45,52,55,60],[47,50,57,62]]
    for bar in range(8):
        ch=prog[bar%4]; t0=bar*4*bt
        for k,c in enumerate(ch): place(b,piano(c,bt*3.6,.25,.4),t0+k*.025+ .03*rng.random())
        place(b,piano(ch[0]-12,bt*3.5,.35,.3),t0)
        for q in range(4):
            if q in (0,2):
                n=int(.35*SR); t=np.arange(n)/SR; kick=np.sin(2*np.pi*(48+60*np.exp(-t*30))*t)*np.exp(-t*9); place(drum,kick*.5,t0+q*bt+(0.0 if q==0 else .02))
            if q in (1,3):
                n=int(.25*SR); t=np.arange(n)/SR; sn=lp(rng.standard_normal(n),2500)*np.exp(-t*22)*.18; place(drum,sn,t0+q*bt+.03)
            for e in (0,.5):
                n=int(.05*SR); hat=hp(rng.standard_normal(n),7000)*np.exp(-np.arange(n)/SR*90)*.05; place(drum,hat,t0+(q+e)*bt+(.06 if e else 0))
        mel=[(0,72,1),(1.5,74,.5),(2,76,1.5)] if bar%2==0 else [(0.5,74,1),(2,71,2)]
        for s,m,l in mel: place(b,piano(m,l*bt,.2,.4),t0+s*bt)
    b=lp(b,2600)
    crack=np.zeros_like(b); idx=rng.integers(0,len(b),int(D*8)); crack[idx]=rng.standard_normal(len(idx))*.12
    crack=hp(crack,1500)+lp(rng.standard_normal(len(b)),1200)*.006
    wob=1+.003*np.sin(2*np.pi*.5*np.arange(len(b))/SR)
    return reverb(b,1.6,.25)+drum+crack
# 3 ambient pads
def p3():
    b=np.zeros(int((D+4)*SR))
    chords=[[50,57,62,66,69],[47,54,59,62,66],[43,50,57,62,64],[45,52,57,61,64]]
    for i,c in enumerate(chords): place(b,pad(c,8.5,.5),i*6)
    for t,m in [(2,74),(7,78),(13,71),(19,73)]: place(b,piano(m,2,.12,.3),t)
    return reverb(lp(b,3000),5,.55)
# 4 rain + soft piano
def p4():
    n=int((D+4)*SR); rain=lp(hp(rng.standard_normal(n),400),6000)*.05
    drops=np.zeros(n); idx=rng.integers(0,n,int(D*180)); drops[idx]=rng.uniform(.1,.6,len(idx)); drops=hp(ss.lfilter([1],[1,-.97],drops),2000)*.08
    b=np.zeros(n); bt=60/60
    notes=[(0,64,3),(3,67,3),(6,71,4),(10,69,2),(12,64,4),(16,62,3),(19,64,5)]
    for s,m,l in notes: place(b,piano(m,l*bt,.3,.5),s*bt); place(b,piano(m-12,l*bt,.18,.4),s*bt+.05)
    for s,m in [(0,40),(8,45),(16,43)]: place(b,piano(m,6,.25,.3),s)
    return reverb(lp(b,4000),3,.45)+rain+drops
# 5 fingerstyle guitar arpeggios
def p5():
    b=np.zeros(int((D+4)*SR)); bt=60/76
    prog=[[40,47,52,55,59],[45,52,57,60,64],[43,50,55,59,62],[38,45,50,54,57]]
    pat=[0,2,3,4,1,3,2,4]
    for bar in range(8):
        ch=prog[bar%4]; t0=bar*4*bt
        for k,p in enumerate(pat):
            place(b,guitar(ch[p],bt*1.6,.5 if k==0 else .3),t0+k*bt/2+.01*rng.random())
    return reverb(lp(b,5000),1.8,.25)
for i,f in [(2,p2)]:
    finish(f(),f'/mnt/user-data/outputs/{i}_{["Soft_piano","Lofi_study","Ambient_pads","Rain_and_piano","Acoustic_guitar"][i-1]}.mp3',D); print(i)
