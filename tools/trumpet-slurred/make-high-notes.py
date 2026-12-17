#!/usr/bin/env python3
"""The notes above C6 for "Trumpet - Slurred" (Orchestra pack): keys 85 to 96.

    make-high-notes.py        writes libraries/iowa-trumpet/high/

The VSCO trumpet stops at C6. From the University of Iowa's Electronic Music
Studios (https://theremin.music.uiowa.edu/MIS.html: "may be downloaded and used
for any projects, without restrictions") come Trumpet.vib.mf.C6D6.aiff and
Trumpet.vib.ff.C6D6.aiff, put in libraries/iowa-trumpet/x/. Keys 85 and 86 are
those recordings; 87 to 96 are its D6 pitched up (ffmpeg with rubberband) and
darkened as they go higher. It prints the volume= and tune= for each note,
which are already in "Trumpet - Slurred.sfz".
"""
import os, subprocess, tempfile, wave
import numpy as np

L = os.path.expanduser('~/WIP/stagerig-sounds/libraries/iowa-trumpet/')

sr=44100
def rd(f): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar','44100','-f','f32le','-'],capture_output=True).stdout,np.float32).copy()
def pitch(x):
    n=1<<17; X=abs(np.fft.rfft(x*np.hanning(len(x)),n)); fr=np.arange(len(X))*sr/n
    best=None
    for m in np.arange(70,100,.05):
        f=440*2**((m-69)/12); s=sum(np.log(1e-6+X[max(0,int((h*f-6)*n/sr)):int((h*f+6)*n/sr)+1].max()) for h in(1,2,3,4))
        if best is None or s>best[0]: best=(s,m)
    return best[1]
def segs(x):
    h=441; e=np.array([np.sqrt(np.mean(x[i:i+h]**2)) for i in range(0,len(x)-h,h)]); th=e.max()*0.02
    on=e>th; out=[]; i=0
    while i<len(on):
        if on[i]:
            j=i
            while j<len(on) and on[j:j+20].any(): j+=1
            if j-i>40: out.append((i*h,j*h))
            i=j
        else: i+=1
    return out
def wr(f,x):
    y=np.clip(x*32767,-32767,32767).astype('<i2')
    with wave.open(f,'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(y.tobytes())
def trim(x):          # to just before it speaks, with a short fade at the end
    h=44; e=np.array([np.sqrt(np.mean(x[i:i+h]**2)) for i in range(0,sr,h)]); s=np.sqrt(np.mean(x[sr//3:sr]**2))
    a=max(0,int(np.argmax(e>s*.04))*h-88); x=x[a:].copy(); x[:44]*=np.linspace(0,1,44); n=4410; x[-n:]*=np.linspace(1,0,n); return x
def dark(x,k):        # the higher the note, the less there is above its fundamental
    n=1<<int(np.ceil(np.log2(len(x)+sr))); X=np.fft.rfft(x,n); f=np.arange(len(X))*sr/n; f0=440*2**((k-69)/12)
    return np.fft.irfft(X*10**(-(k-86)*.35*np.log2(np.maximum(f/f0,1))/20),n)[:len(x)].astype(np.float32)

def mid(x): return x[int(.3*sr):int(1.5*sr)]

os.makedirs(L+'high',exist_ok=True)
T=tempfile.mkdtemp()
for dyn in ('mf','ff'):
    x=rd(L+f'x/Trumpet.vib.{dyn}.C6D6.aiff')
    src={84+i:trim(x[max(0,a-2205):b]) for i,(a,b) in enumerate(segs(x))}; p={k:pitch(mid(s)) for k,s in src.items()}
    for k in range(85,97):
        if k in src: y=src[k]; cents=round(100*(k-p[k]))
        else:
            wr(T+'/t.wav',src[86]*.5)
            subprocess.run(['ffmpeg','-y','-v','error','-i',T+'/t.wav','-af',f'rubberband=pitch={2**((k-p[86])/12)}:formant=shifted:pitchq=quality:window=short:transients=crisp','-c:a','pcm_f32le',T+'/t2.wav'],check=True)
            y=dark(trim(rd(T+'/t2.wav')),k); cents=0
        y=y*(.5/abs(y).max()); wr(L+f'high/Trumpet {k} {dyn}.wav',y)
        vol=-18-10*np.log10(np.mean(y[sr//4:sr*5//4]**2))+(k-84)*-.1
        print(f'Trumpet {k} {dyn}.wav volume={vol:.1f} tune={cents}')
