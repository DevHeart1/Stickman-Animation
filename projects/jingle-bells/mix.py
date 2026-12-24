"""The whole soundtrack of the Jingle Bells video: the raw voiceover (same timing), the tune from score.py, effects.
  python3 projects/jingle-bells/mix.py WORKDIR      (WORKDIR/es holds the earshot effects; writes WORKDIR/mix.wav, cues.json, report.txt)
earshot: earshot make --sound NAME --n 1 -o es/NAME_WITH_UNDERSCORE.wav  for the names in ES below.
sfx/*.mp3 beside this file are ElevenLabs takes (eleven_text_to_sound_v3).
The voice file is sfx-free and uncut; it starts at 1.012 s, where it sat in the delivered video.
"""
import os, sys, json, subprocess, numpy as np, soundfile as sf
from scipy.signal import butter, sosfiltfilt, resample_poly
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '../..'); sys.path.insert(0, HERE)
import score
SR = 48000; T = 76.87; N = int(T * SR); OFF = 1.012; W = sys.argv[1].rstrip('/') + '/'
ES = 'whoosh/soft whoosh/deep swoosh/in pop/soft pop/pluck stamp/press marker/whiteboard paper/page heart/beat horse/neigh'.split()
dB = lambda d: 10 ** (d / 20)
level = lambda a: 20 * np.log10(np.sqrt((a ** 2).mean()) + 1e-9)
def filt(x, f, kind='low', order=2): return sosfiltfilt(butter(order, np.array(f) / (SR / 2), btype=kind, output='sos'), x, axis=0)
def load(p, mono=True):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1' if mono else '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.float32).astype(float); return x if mono else x.reshape(-1, 2)

# ---------------- voice
timing = json.load(open(HERE + '/timing.json')); words = [(w['disp'], w['s'] + OFF, w['e'] + OFF) for w in timing['words']]
raw = load(ROOT + '/audio/voiceovers/Jingle-Bells.mp3'); v = np.zeros(N); i = int(OFF * SR); v[i:i + len(raw)] = raw[:N - i]
t = np.arange(N) / SR; v *= dB(np.interp(t, [0, 52.10, 52.22, 54.20, 54.34, T], [0, 0, 9, 9, 0, 0]))  # "Mission Control held its breath" was recorded as a whisper
sf.write(W + 'v_raw.wav', v, SR, subtype='FLOAT')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', W + 'v_raw.wav', '-af', 'highpass=f=70,acompressor=threshold=-24dB:ratio=3:attack=6:release=120:knee=6,volume=17.5dB,alimiter=limit=-3.2dB:level=disabled:attack=1.5:release=45', '-ar', str(SR), '-c:a', 'pcm_f32le', W + 'v.wav'], check=True)
v, _ = sf.read(W + 'v.wav'); v = v[:N]; speech = np.zeros(N, bool)
for _, a, b in words: speech[int(a * SR):int(b * SR)] = True
VL = level(v[speech])

# ---------------- music: each part set against the voice, then lifted in the pauses
UNDER = dict(box=-8, piano=-9, race=-9, holy=-8, hall=-17, press=-10, title=-9, strange=-9, lounge=-9.5, ufo=-11.5, breath=-19, radio=-9.5, swell=-9, santa=-4.5, sneak=-9, museum=-9, ride=-6)
parts, _ = score.build(W + 'score')
music = np.zeros((N, 2))
for k, (i, x) in parts.items():
    loud = np.abs(x).max(1) > np.abs(x).max() * .03
    music[i:i + len(x)] += x * dB(VL + UNDER[k] + (0 if k in ('hall', 'breath') else 2) - level(x[loud]))
# speech with the little gaps between words filled in: the music only rises in real pauses
spans = []
for _, a, b in words:
    if spans and a - spans[-1][1] < .42: spans[-1][1] = b
    else: spans.append([a, b])
step = 480; tt = np.arange(0, N, step) / SR; talk = np.zeros(len(tt))
for a, b in spans: talk[(tt >= a - .10) & (tt <= b + .04)] = 1
g = np.zeros(len(tt)); cur = 0.
for n, q in enumerate(talk): cur += (q - cur) * (.22 if q > cur else .045); g[n] = cur
duck = np.interp(t, tt, g)
music *= dB(4.5 * (1 - duck))[:, None]
def carve(x, depth): return x - filt(x, [850, 4300], 'band') * (depth * duck)[:, None]  # leave room where the words live
music = carve(music, .68)

# ---------------- effects, matched to the picture (seconds of the video)
fx = np.zeros((N, 2)); bed = np.zeros((N, 2)); cues = []
def put(name, at, under, pan=0., dur=None, skip=0., fade=.08, low=None, high=None, label=None, hit=False):
    p = (W + 'es/' + name.replace('/', '_') + '.wav') if '/' in name else HERE + f'/sfx/{name}.mp3'
    x = load(p)[int(skip * SR):]
    if low: x = filt(x, low)
    if high: x = filt(x, high, 'high')
    if dur:
        n = int(dur * SR)
        if n > len(x): x = np.concatenate([x] + [x] * int(np.ceil(n / len(x))))  # loops
        x = x[:n]
    w = min(len(x), int(fade * SR)); x = x.copy(); x[-w:] *= np.linspace(1, 0, w); x[:200] *= np.linspace(0, 1, 200)
    loud = np.abs(x) > np.abs(x).max() * .05; x *= dB(VL + under - level(x[loud]))
    lead = int(np.argmax(np.abs(x) > np.abs(x).max() * .4)) if hit else 0
    i = int(at * SR) - lead; x = x[max(0, -i):]; i = max(0, i); x = x[:N - i]
    bus = bed if dur else fx; bus[i:i + len(x), 0] += x * np.cos((pan + 1) * np.pi / 4) * 1.414; bus[i:i + len(x), 1] += x * np.sin((pan + 1) * np.pi / 4) * 1.414
    cues.append({'f': round(at * 30), 'kind': 'hit', 'id': label or name})
put('whoosh/soft', 0.91, -13, hit=True); put('pop/soft', 1.30, -9, .2, hit=True, label='find-christmas tag')
put('stamp/press', 4.47, -2, hit=True, label='0 FOUND stamp'); put('pop/pluck', 4.75, -10, .2, hit=True)
put('whoosh/soft', 5.84, -13, hit=True); put('paper/page', 11.05, -10, -.4, hit=True, label='poster')
put('whoosh/soft', 13.44, -13, hit=True)
put('jog', 13.55, -10, .25, dur=4.5, fade=.1, label='harness bells'); put('glide', 13.55, -13, .1, dur=4.5, fade=.1, label='sleigh on snow')
put('horse/neigh', 14.75, -12, .6, hit=True, label='horse'); put('pop/soft', 16.62, -11, hit=True, label='nice sleigh bubble')
put('crash', 18.10, -1, hit=True, label='crash into snowbank'); put('pop/pluck', 18.22, -9, hit=True, label='UPSOT tag')
put('marker/whiteboard', 20.18, -9, dur=.5, skip=.1, label='red cross')
put('crowd', 21.35, -17, dur=3.6, fade=.8, label='theatre crowd')
put('press', 29.35, -11, -.35, dur=3.3, fade=.3, label='printing press')
put('stamp/press', 32.74, -5, hit=True, label='NEW TITLE'); put('pop/soft', 32.80, -9, hit=True)
put('whoosh/soft', 33.74, -13, hit=True); put('pop/pluck', 37.45, -8, .2, hit=True, label='santa hat drops'); put('shake', 37.5, -12, .2, dur=1.1, fade=.3, label='bells on the hat')
put('whoosh/deep', 39.74, -11, hit=True, label='out to space'); put('whoosh/soft', 42.28, -13, hit=True)
put('radio', 45.67, -14, dur=1.0, fade=.2, label='radio to control'); put('whoosh/soft', 47.51, -13, hit=True); put('pop/soft', 48.15, -11, hit=True, label='UFO bubble')
put('heart/beat', 52.45, -9, dur=1.9, fade=.2, label='held breath')
put('radio', 54.42, -9, dur=2.9, fade=.6, label='radio crackle')
put('shake', 59.08, -5.5, .35, dur=1.55, fade=.25, label='string of sleigh bells')
put('swoosh/in', 61.90, -5, hit=True, label='here he comes')
put('shake', 61.93, -4, -.45, dur=2.2, fade=.4, label='SANTA bells left'); put('jog', 61.95, -6, .45, dur=2.2, fade=.4, label='SANTA bells right'); put('stamp/press', 61.93, -6, hit=True, low=900, label='reveal thump')
put('laugh', 63.02, -8, dur=1.6, fade=.3, label='mission control laughs')
put('whoosh/soft', 63.98, -13, hit=True); put('pop/soft', 64.45, -11, hit=True, label='smuggled tag'); put('pop/pluck', 66.35, -12, .3, hit=True, label='shh bubble')
put('whoosh/soft', 68.01, -13, hit=True); put('whoosh/soft', 72.88, -13, hit=True)
put('jog', 73.0, -9, .15, dur=3.85, fade=.4, label='ride home bells'); put('glide', 73.0, -15, dur=3.85, fade=.4, label='ride home runners'); put('pop/pluck', 75.45, -10, hit=True, label='QUITE A RIDE tag')

fx = carve(fx, .4) + carve(bed, .62) * dB(-3.5 * duck)[:, None]

# ---------------- master: -9.7 LUFS, true peak under -1.3 dBTP after AAC
# critique's three notes: a low hit under the big moments, wider stereo, softer bells
def sub(at, under, dur=.9, f0=92, f1=38):
    n = int(dur * SR); k = np.arange(n) / SR; x = np.sin(2 * np.pi * np.cumsum(f1 + (f0 - f1) * np.exp(-k * 9)) / SR) * np.exp(-k * 4.2); x[:300] *= np.linspace(0, 1, 300); x *= dB(VL + under - level(x[:n // 3])); i = int(at * SR); x = x[:N - i]; fx[i:i + len(x)] += x[:, None]
for at, under in ((4.47, -5), (18.10, -6), (32.74, -7), (61.93, -2.5), (73.0, -7), (76.10, -5)): sub(at, under)
def wide(x, k, late=.011):
    m, sd = x.mean(1), (x[:, 0] - x[:, 1]) / 2; low = filt(m, 300, 'high'); d = int(late * SR); echo = np.concatenate([np.zeros(d), low[:-d]])
    sd = sd * k + .22 * echo; return np.stack([m + sd, m - sd], 1)
def soften(x, cut=.42): return x - cut * filt(x, 4500, 'high')
music = soften(wide(music, 1.8)); fx = soften(wide(fx, 1.4, .007))
mix = np.stack([v, v], 1) + music + fx
for n, x in (('m', music), ('fx', fx), ('pre', mix)): sf.write(W + n + '.wav', x, SR, subtype='FLOAT')
def run(lift, ceil):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', W + 'pre.wav', '-af', f'volume={lift}dB,aresample=192000,alimiter=limit={ceil}dB:level=disabled:attack=2:release=60,aresample={SR}', '-c:a', 'pcm_s24le', W + 'mix.wav'], check=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', W + 'mix.wav', '-c:a', 'aac', '-b:a', '256k', W + 'mix.m4a'], check=True)
    e = subprocess.run(['ffmpeg', '-nostats', '-hide_banner', '-i', W + 'mix.m4a', '-af', 'ebur128=peak=true:framelog=quiet', '-f', 'null', '-'], capture_output=True, text=True).stderr.split('\n')
    f = lambda key: float([l for l in e if key in l][-1].split()[1]); return f('I:'), f('Peak:')
lift, ceil = 0., -2.2
for _ in range(8):
    I, P = run(lift, ceil); print(f'lift {lift:+.2f} dB, ceiling {ceil:.1f} -> {I} LUFS, true peak {P} dBTP after AAC')
    if abs(I + 9.7) < .15 and P <= -1.3: break
    lift += (-9.7 - I) * 1.15; ceil -= max(0, P + 1.45)
json.dump({'fps': 30, 'events': sorted(cues, key=lambda c: c['f'])}, open(W + 'cues.json', 'w'))

# ---------------- can every word be heard? voice against everything else, in the band that carries words
B = lambda x: filt(x, [800, 4000], 'band', 4)
vb, ob = B(v), B((music + fx).mean(1)); mb, eb = B(music.mean(1)), B(fx.mean(1)); snr = []
for d, a, b in words: q = slice(int(a * SR), int(b * SR)); snr.append((level(vb[q]) - level(ob[q]), a, d, 'music' if level(mb[q]) > level(eb[q]) else 'effect'))
under = lambda x, a, b: level(v[int(a * SR):int(b * SR)][speech[int(a * SR):int(b * SR)]]) - level(x[int(a * SR):int(b * SR)][speech[int(a * SR):int(b * SR)]].mean(1))
pause = ~np.interp(t, tt, talk).astype(bool)
print(f'music under the voice while speaking: {under(music, 0, T):.1f} dB; music in the pauses: {level(music[pause].mean(1)) - VL:+.1f} dB against the voice')
print(f'words: median {np.median([s[0] for s in snr]):.1f} dB clear of the rest; under 6 dB: {sum(s[0] < 6 for s in snr)} of {len(snr)}', [(d, round(a, 2), round(float(s), 1), why) for s, a, d, why in sorted(snr) if s < 3])
