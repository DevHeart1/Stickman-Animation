"""Jingle Bells (James Lord Pierpont, 1857; free for anyone to use) told in the order of the story.
  python3 projects/jingle-bells/score.py OUTDIR   -> one wav per section plus music.wav
"""
import sys, os, json; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../engine/tools'))
import numpy as np, soundfile as sf
from band import Score, room, SR
# --- The song exactly as written on the sheets the channel owner sent (F major). One sheet eighth = one beat here; numbers are the sheet's bars.
C, D, E, F, G, A, Bb, c, d = 60, 62, 64, 65, 67, 69, 70, 72, 74
T = {1: [(C, 1), (A, 1), (G, 1), (F, 1)], 2: [(C, 3), (C, .5), (C, .5)], 4: [(D, 4)], 5: [(D, 1), (Bb, 1), (A, 1), (G, 1)], 6: [(E, 4)], 7: [(c, 1), (c, 1), (Bb, 1), (G, 1)], 8: [(A, 4)],
     14: [(c, 1)] * 4, 15: [(d, 1), (c, 1), (Bb, 1), (G, 1)], 16: [(F, 2), (c, 2)],
     17: [(A, 1), (A, 1), (A, 2)], 19: [(A, 1), (c, 1), (F, 1.5), (G, .5)], 20: [(A, 4)], 21: [(Bb, 1)] * 4, 22: [(Bb, 1), (A, 1), (A, 1), (A, .5), (A, .5)], 23: [(A, 1), (G, 1), (G, 1), (A, 1)], 24: [(G, 2), (c, 2)],
     31: [(c, 1), (Bb, 1), (G, 1), (E, 1)], 32: [(G, 2), (F, 2)]}
for new, old in ((3, 1), (9, 1), (10, 2), (11, 1), (12, 4), (13, 5), (18, 17), (25, 17), (26, 17), (27, 19), (28, 20), (29, 21), (30, 22)): T[new] = T[old]
bars = lambda *n: [T[i] for i in n]
# chords, counted from F
H = {'I': (0, 4, 7), 'IV': (5, 9, 12), 'V7': (7, 11, 17), 'II': (2, 6, 12)}
BASS = {'I': (0, -5), 'IV': (5, 0), 'V7': (7, 2), 'II': (2, -3)}
S = Score()
def oompah(s, chords, prog=0, bass=32, beat=0, vel=62, bv=78, up=0, short=.45, pan=70, bpan=60, on=(1, 3)):
    for ch in chords:
        lo, hi = BASS[ch]; s.play(bass, 41 + lo, beat, 1.6, bv, bpan, gate=.7); s.play(bass, 41 + hi, beat + 2, 1.6, bv - 6, bpan, gate=.7)
        for q in on: s.play(prog, [53 + up + n for n in H[ch]], beat + q, short, vel, pan)
        beat += 4
def bells(s, beats, vel=70, beat=0, step=1, pan=78):
    for i in range(int(beats / step)): s.play('kit', 83, beat + i * step, .5, vel + (14 if i % 2 == 0 else 0), pan, loose=.004)

# 1. Hook, a bright music box: "Jingle bells, jingle bells, jingle all the way" (bars 17-20), up to the stamp at 4.47
s = S.section('box', .10, 219.7); m = bars(17, 18, 19, 20)
s.line(10, m, up=12, vel=108, pan=58); s.line(8, m, up=12, vel=92, pan=70); s.line(9, m, up=24, vel=50, pan=52); s.line(45, m, vel=76, pan=76)
oompah(s, ['I'] * 4, 45, 32, vel=60, bv=80); bells(s, 16, 62)
# 2. 1857, at his piano: "Dashing through the snow, in a one-horse open sleigh, o'er the fields we go" (bars 1-6)
s = S.section('piano', 5.93, 190); m = bars(1, 2, 3, 4, 5, 6)
s.line(3, m, vel=88, pan=72); s.line(3, m, up=12, vel=50, pan=72)
oompah(s, ['I', 'I', 'I', 'IV', 'IV', 'V7'], 3, 3, vel=52, bv=66, pan=56, bpan=48)
# 3. The race: "Oh what fun it is to ride in a one-horse open sleigh, hey!" (bars 21-24), into the crash at 18.10
s = S.section('race', 13.53, 211); m = bars(21, 22, 23, 24)
s.line(110, m, vel=98, pan=48, gate=.8); s.line(72, m, up=12, vel=64, pan=84); s.line(105, m, vel=62, pan=88, gate=.6)
oompah(s, ['IV', 'I', 'II', 'V7'], 105, 32, vel=74, bv=96, pan=84); oompah(s, ['IV', 'I', 'II', 'V7'], 48, 43, vel=46, bv=60, pan=60)
for i in range(16): s.play('kit', 77 if i % 2 else 76, i, .3, 74); s.play('kit', 77, i + .5, .3, 48)
for i, n in enumerate((60, 62, 64, 65, 67, 69, 70, 72)): s.play(48, n + 12, 14 + i * .25, .3, 70 + i * 4, 56)
# 4. "Not exactly a holy night": "Jingle bells" sung like a hymn, cut off by the red cross, then two plucks
s = S.section('holy', 19.17, 142)
for q, l in ((0, .5), (.5, .5), (1, 1.35)): s.play(52, [A, A + 12, 53, 65], q, l, 92, 64, gate=1); s.play(19, [A, A + 12, 53, 65], q, l, 52, 64, gate=1)
s.play(45, [60, 48], 3.62, .4, 96); s.play(45, [53, 41], 4.3, .4, 100); s.play(70, 53, 4.3, .5, 70)
# 5. Ordway Hall: one cello starts the verse, then only low held notes while the hard part is told
s = S.section('hall', 21.30, 124)
s.line(42, bars(1), up=-12, vel=78, pan=58, gate=1.02); s.play(42, 48, 4.1, 3.6, 72, 58); s.play(48, [41, 48], 0, 7.6, 40, 70); s.play(42, 41, 7.7, 9.0, 46, 60); s.play(48, 48, 7.9, 8.6, 32, 70)
# 6. The printer: "...ride and sing a sleighing song tonight, oh!" (bars 14-16), straight into the new title
s = S.section('press', 29.30, 210.5); m = bars(14, 15, 16)
s.line(71, m, vel=74, pan=52, gate=.7); s.line(45, m, vel=86, pan=74); oompah(s, ['V7', 'V7', 'I'], 3, 32, vel=54, bv=84, pan=78)
for i in range(8): s.play('kit', 38, 10 + i * .25, .2, 26 + i * 7)
s.play(48, [60, 64, 67, 70], 10, 2, 66, 60)
# 7. New title, "Jingle Bells" 32.72: the chorus, then "one-horse open sleigh!" (bars 17-20, 31-32)
s = S.section('title', 32.72, 211); m = bars(17, 18, 19, 20, 31, 32); ch = ['I', 'I', 'I', 'I', 'V7', 'I']
s.line(61, m, up=-5, vel=80, pan=58); s.line(61, m, vel=88, pan=58); s.line(48, m, up=12, vel=84, pan=50); s.line(9, m, up=12, vel=70, pan=80); s.line(73, m, up=12, vel=60, pan=84)
oompah(s, ch, 48, 58, vel=62, bv=80); oompah(s, ch, 45, 43, vel=66, bv=78, up=12, pan=84); bells(s, 24, 74)
s.play('kit', 49, 0, 4, 78); s.play(47, 41, 0, 1, 86); s.play(47, 48, 18, 1, 80); s.play(47, 41, 20, 1, 96); s.play('kit', 49, 20, 4, 66); s.play(61, [65, 69, 72, 77], 22, .8, 92)
# 8. "Even stranger": the same tune gone minor and tiny
s = S.section('strange', 39.95, 190); q = 0
for p, l in [(A - 1, .5), (A - 1, .5), (A - 1, 1), (A - 1, .5), (c, .5), (F, .75), (G, .25), (A - 1, 3)]: s.play(8, p + 12, q, l, 88, 74); s.play(11, p, q, l * 1.5, 66, 52); q += l
s.play(44, [53, 56, 60, 65], 0, 8, 58, 64); s.play(48, [29, 41], 0, 8, 66, 64); s.play(46, 89, 7, 1, 40)
# 9. Gemini 6: 1960s space lounge, the chorus swung on vibraphone
s = S.section('lounge', 42.40, 183.6); m = [T[25], T[26], [(A, 1), (c, 1), (F, 5 / 3), (G, 1 / 3)], T[28]]
s.line(11, m, up=12, vel=98, pan=52); s.line(11, m, vel=62, pan=52); s.line(73, m, up=12, vel=42, pan=84)
for i, n in enumerate((41, 45, 48, 50, 41, 38, 36, 40, 41, 45, 48, 45, 41, 39, 38, 36)): s.play(32, n, i, .95, 92, 62)
for b, chd in enumerate(((57, 60, 64), (57, 60, 62), (57, 60, 64), (58, 62, 65))):
    for q in (1, 3): s.play(26, list(chd), b * 4 + q - (1 / 3 if q == 3 else 0), .5, 62, 86)
for i in range(16):
    s.play('brush', 51, i, .4, 62)
    if i % 2: s.play('brush', 51, i + 2 / 3, .3, 44); s.play('brush', 38, i, .3, 54)
# 10. The UFO: low strings and far-off bells (the wavering "signal" voice is added below)
s = S.section('ufo', 47.60, 140); s.play(44, [50, 57, 62, 65], 0, 5.5, 60, 60); s.play(44, [49, 56, 61, 65], 5.5, 5.2, 64, 60); s.play(43, 26, 0, 10.6, 74, 64)
for q in (3, 3.5, 4, 5.5, 6, 6.5): s.play(8, 93, q + .3, .5, 44, 90); s.play('kit', 83, q + .3, .4, 40)
# 11. Held breath: one thin high note, gone before the radio opens
s = S.section('breath', 52.30, 120); s.play(44, [91, 92], 0, 3.6, 34, 64)
# 12. Through the radio: a tiny harmonica with the chorus, then the swell
s = S.section('radio', 57.13, 200); s.line(22, bars(17, 18, 19, 20), vel=102, gate=.9)
s = S.section('swell', 60.70, 200)
for i in range(16): s.play('kit', 38, i * .25, .2, 16 + i * 5); s.play(47, 48, i * .25, .25, 22 + i * 5)
s.play(48, [48, 55, 60, 64, 70], 0, 4.05, 80, 60); s.play(44, [79, 82, 84], 1, 3.05, 78, 50); s.play('kit', 55, 2.6, 1.4, 50)
for i, n in enumerate((60, 62, 64, 65, 67, 69, 70, 72, 74, 76, 77, 79, 84)): s.play(46, n, 2.6 + i * .108, .5, 70 + i * 3, 84)
# 13. SANTA, 61.93: everybody
def tutti(s, m, chords, v=1.0):
    L = lambda pr, up, vel, pan, **k: s.line(pr, m, up=up, vel=int(vel * v), pan=pan, **k)
    L(56, 0, 112, 54, gate=.82); L(61, 0, 104, 74, gate=.85); L(60, -12, 92, 44); L(48, 12, 104, 40); L(49, 24, 84, 48); L(72, 24, 84, 88); L(9, 12, 98, 84); L(14, 0, 96, 70)
    b = 0
    for ch in chords:
        lo, hi = BASS[ch]; s.play(58, 29 + lo, b, 1.7, int(108 * v), 62, gate=.8); s.play(58, 29 + hi + 12 * (hi < 0), b + 2, 1.7, int(100 * v), 62, gate=.8); s.play(43, 41 + lo, b, 2, int(90 * v), 78); s.play(43, 41 + hi, b + 2, 2, int(84 * v), 78)
        for q in range(4): s.play(57, [53 + n for n in H[ch]], b + q, .6, int((86 if q % 2 else 70) * v), 86)
        for q in (1, 3): s.play('kit', 38, b + q, .3, int(76 * v)); s.play('kit', 38, b + q + .5, .3, int(44 * v))
        for q in (0, 2): s.play('kit', 36, b + q, .5, int(96 * v)); s.play(47, 41 + (lo if q == 0 else hi), b + q, 1, int(96 * v), 60)
        for q in range(8): s.play('kit', 83, b + q * .5, .4, int((106 if q % 2 == 0 else 72) * v), loose=.004)
        b += 4
s = S.section('santa', 61.93, 224.3); tutti(s, bars(25, 26), ['I', 'I']); s.play('kit', 49, 0, 6, 118); s.play('kit', 57, 0, 6, 104); s.play('kit', 49, 4, 4, 88)
# 14. How they did it: sneaky bassoon and plucks, "jingle all the way ... one-horse open sleigh, hey!" (bars 19-20, 23-24)
s = S.section('sneak', 64.07, 200); m = bars(19, 20, 23, 24)
s.line(70, m, up=-12, vel=98, pan=54, gate=.55); s.line(45, m, vel=92, pan=72); s.line(71, m, vel=66, pan=84, gate=.6); s.line(13, m, up=12, vel=50, pan=88)
oompah(s, ['I', 'I', 'II', 'V7'], 45, 43, vel=66, bv=84, pan=80); bells(s, 16, 60)
for i in range(4): s.play('kit', 38, 14 + i * .5, .2, 40 + i * 10)
# 15. First song in space: celesta and strings, the chorus again
s = S.section('museum', 68.87, 234); m = bars(17, 18, 19, 20)
s.line(8, m, up=12, vel=100, pan=74); s.line(48, m, up=12, vel=90, pan=48); s.line(60, m, up=-12, vel=84, pan=60); s.line(9, m, up=24, vel=56, pan=84); s.line(45, m, vel=80, pan=78)
oompah(s, ['I'] * 4, 48, 43, vel=60, bv=88); bells(s, 16, 84); s.play('kit', 49, 0, 4, 60)
for i in range(12): s.play('kit', 38, 13 + i * .25, .2, 26 + i * 6)
# 16. The ride home: "Oh what fun it is to ride in a one-horse open sleigh!" (bars 29-32) and out
s = S.section('ride', 72.97, 230); tutti(s, bars(29, 30, 31), ['IV', 'I', 'V7'], .97)
s.play('kit', 49, 0, 5, 104)
for q, v, note, l in ((12, 112, G, 1.8), (14, 118, F, 1.9)):
    for pr, up, pan in ((56, 0, 54), (61, -12, 74), (48, 12, 50), (9, 12, 84), (14, 0, 70)): s.play(pr, note + up, q, l, v, pan)
    s.play('kit', 36, q, .5, v); s.play('kit', 49, q, 4, v - 6)
s.play(61, [52, 58, 60], 12, 1.8, 104, 60); s.play(58, 36, 12, 1.8, 108, 62); s.play(61, [53, 57, 60], 14, 1.9, 112, 60); s.play(58, 29, 14, 1.9, 116, 62); s.play(47, 41, 14, 1, 118)
for i in range(6): s.play('kit', 83, 12 + i * .5, .5, 100 - i * 4)

ROOM = dict(box=(.7, .14), piano=(.5, .16), race=(.6, .12), holy=(2.6, .45), hall=(2.2, .4), press=(.7, .14), title=(1.2, .2), strange=(2.4, .45), lounge=(.9, .18), ufo=(2.8, .5), breath=(2, .4), radio=(.3, .05), swell=(1.4, .2), santa=(1.6, .24), sneak=(.7, .15), museum=(1.5, .26), ride=(1.6, .22))
# where a section must stop dead (seconds in the video) and how long it takes to go
CUT = dict(box=(4.45, .03), piano=(13.50, .10), race=(18.05, .02), holy=(21.40, .2), hall=(29.40, .4), press=(32.74, .06), title=(39.75, .25), strange=(42.42, .12), lounge=(47.62, .15), ufo=(52.28, .12), breath=(54.35, .25), radio=(61.95, .04), swell=(61.95, .02), santa=(64.20, .22), sneak=(68.95, .2), museum=(73.0, .1), ride=(76.86, .28))

def theremin(notes, sr=SR):
    """A wavering electric voice sliding between notes: [(t, midi, level) ...] on its own clock."""
    n = int((notes[-1][0] + .1) * sr); t = np.arange(n) / sr; T = [q[0] for q in notes]; f0 = np.interp(t, T, [q[1] for q in notes]); lv = np.interp(t, T, [q[2] for q in notes]); hz = 440 * 2 ** ((f0 + .32 * np.sin(2 * np.pi * 5.6 * t) * np.clip(t * 2, 0, 1) - 69) / 12); ph = 2 * np.pi * np.cumsum(hz) / sr
    x = (np.sin(ph) + .28 * np.sin(2 * ph) + .1 * np.sin(3 * ph)) * lv; return np.stack([x * .8, x], 1)

def build(folder):
    os.makedirs(folder, exist_ok=True); out = S.render(folder); T = 76.87; mix = np.zeros((int(T * SR), 2)); parts = {}
    b = 60 / 140; n = [(0, A + 12, 0)]; q = .15
    for l in (1, 1, 2, 1, 1, 2.2): n += [(q, A + 11.1, .25), (q + .10, A + 12, 1), (q + l * b - .07, A + 12, .8)]; q += l * b
    n += [(q + .25, 84, .6), (q + 1.0, 75, .0)]; th = theremin(n) * .085; o, x = out['ufo']; i = int(.5 * SR); x[i:i + len(th)] += th[:len(x) - i]
    from scipy.signal import butter, sosfilt
    for k, (t0, x) in out.items():
        x = x.astype(float)
        if k == 'radio': x = np.repeat(x.mean(1, keepdims=True), 2, 1); x = sosfilt(butter(3, [420, 3600], 'band', fs=SR, output='sos'), x, axis=0); x /= np.abs(x).max() + 1e-9; x = np.tanh(2.2 * x) * .30
        x = room(x, *ROOM[k]); end, fade = CUT.get(k, (None, 0))
        if end:
            m = int((end - t0) * SR); w = int(max(fade, .004) * SR); x = x[:m].copy(); x[-w:] *= np.cos(np.linspace(0, np.pi / 2, w))[:, None]
        i = int(t0 * SR); a = max(0, -i); x = x[a:]; i = max(0, i); x = x[:len(mix) - i]; parts[k] = (i, x)
    return parts, mix

if __name__ == '__main__':
    P, mix = build(sys.argv[1])
    for k, (i, x) in P.items():
        sf.write(os.path.join(sys.argv[1], k + '.wav'), x, SR, subtype='FLOAT'); mix[i:i + len(x)] += x; print(f'{k:8s} {i / SR:6.2f}-{(i + len(x)) / SR:6.2f}  peak {np.abs(x).max():.2f}  rms {20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9):6.1f} dB')
    sf.write(os.path.join(sys.argv[1], 'music.wav'), mix, SR, subtype='FLOAT'); json.dump({k: i / SR for k, (i, x) in P.items()}, open(os.path.join(sys.argv[1], 'parts.json'), 'w'))
