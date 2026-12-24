"""Mix for the rig test: voice untouched in time, a few real effects around it.
usage: mix.py WORKDIR/ OUT.wav CUES.json   (WORKDIR holds vo.wav and sfx/)
Effects come from earshot (github.com/leonxlnx/earshot):
  earshot make "six variations of a single footstep of a leather shoe on a wooden floor" -o sfx/step.wav
  earshot make --sound thump/soft --n 2 -o sfx/sit.wav
  earshot make --sound cloth/rustle --n 2 -o sfx/rustle2.wav
  earshot make --sound clap/hands --n 2 -o sfx/pat.wav
"""
import sys, json, subprocess, numpy as np, soundfile as sf
from scipy.signal import butter, sosfiltfilt, resample_poly
SR=48000; N=int(350/30*SR); S,out,cues=sys.argv[1:4]
def load(p):
    x,r=sf.read(p,always_2d=True); x=x.mean(1)
    if r!=SR:
        from math import gcd; g=gcd(int(r),SR); x=resample_poly(x,SR//g,int(r)//g)
    return x
lp=lambda x,f: sosfiltfilt(butter(2,f/(SR/2),output='sos'),x)
fx=np.zeros((N,2)); C=[]
def put(name,frame,db,pan=0.,cut=None,label=None):
    x=load(S+'sfx/'+name); x=lp(x,cut) if cut else x; x=x/np.abs(x).max(); k=int(np.argmax(np.abs(x)>.35)); a=int(frame/30*SR)-k; x=x*10**(db/20)
    i=max(0,a); x=x[i-a:][:N-i]; L=np.cos((pan+1)*np.pi/4)*1.414; R=np.sin((pan+1)*np.pi/4)*1.414; fx[i:i+len(x),0]+=x*L; fx[i:i+len(x),1]+=x*R; C.append({'t':round(frame/30,3),'name':label or name.split('.')[0]})
# heels land .76 of the way through each 14-frame step; the first two are on boards, the rest on the rug
for i in range(6): put(f'step_{i+1}.wav',i*14+10.6,[-13,-12,-15,-15,-16,-18][i],pan=[-.6,-.45,-.3,-.15,-.05,0][i],cut=None if i<2 else 1500,label=f'step {i+1}')
put('rustle2_2.wav',226,-22,label='cloth as he bends'); put('sit_1.wav',241,-10,label='sits'); 
for f in (250,262): put('pat_1.wav',f,-15,cut=2600,label='knee pat')
v,r=sf.read(S+'vo.wav',always_2d=True); v=v.mean(1)[:N]; v=np.pad(v,(0,N-len(v))); sf.write(S+'v_raw.wav',v,SR,subtype='FLOAT'); sf.write(S+'fx.wav',fx,SR,subtype='FLOAT')
def run(post,gain=17.5):
    g=f"[0:a]highpass=f=70,acompressor=threshold=-24dB:ratio=3:attack=6:release=120:knee=6,volume={gain}dB,alimiter=limit=-3.2dB:level=disabled:attack=1.5:release=45,aformat=channel_layouts=stereo[v];[1:a]anull[f];[v][f]amix=inputs=2:normalize=0,volume={post}dB,alimiter=limit=-2.2dB:level=disabled:attack=1:release=40[o]"
    subprocess.run(['ffmpeg','-v','error','-y','-i',S+'v_raw.wav','-i',S+'fx.wav','-filter_complex',g,'-map','[o]','-c:a','pcm_s24le','-ar','48000',out],check=True); subprocess.run(['ffmpeg','-v','error','-y','-i',out,'-c:a','aac','-b:a','256k',S+'t.m4a'],check=True)
    t=subprocess.run(['ffmpeg','-nostats','-hide_banner','-i',S+'t.m4a','-af','ebur128=peak=true:framelog=quiet','-f','null','-'],capture_output=True,text=True).stderr; f=lambda k: float([l for l in t.split('\n') if k in l][-1].split()[1]); return f('I:'),f('Peak:')
lo=2.
for _ in range(7):
    I,P=run(lo); print(f'lift {lo:.1f} dB -> {I} LUFS, true peak {P} dBTP after AAC')
    if abs(I+9.7)<.15: break
    lo+= (-9.7-I)*1.15
json.dump({'fps':30,'events':[{'f':round(c['t']*30),'kind':'hit','id':c['name']} for c in C]},open(cues,'w'))
