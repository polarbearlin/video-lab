#!/usr/bin/env python3
"""配乐和音效全部用代码合成（numpy），时间点和 film.js 的剪辑表一致。输出 build/score.wav（48k 立体声）。"""
import wave
from pathlib import Path
import numpy as np
SR, D = 48000, 68.0
N = int(SR * D); rng = np.random.default_rng(11); T = np.arange(N) / SR
mus, sfx = np.zeros((N, 2)), np.zeros((N, 2))
hz = lambda m: 440 * 2 ** ((m - 69) / 12)

def add(bus, t, s, g=1., pan=0.):
    i = int(t * SR); s = s[:max(0, N - i)]
    if i < 0 or not len(s): return
    if s.ndim == 1: s = np.stack([s * np.cos((pan + 1) * np.pi / 4), s * np.sin((pan + 1) * np.pi / 4)], 1) * 1.2
    bus[i:i + len(s)] += s * g

def band(x, lo, hi):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    return np.fft.irfft(X / (1 + (lo / np.maximum(f, 1)) ** 6) ** .5 / (1 + (f / hi) ** 6) ** .5, len(x))

def env(n, a, r):
    e = np.ones(n); A, R = int(a * SR), int(r * SR); e[:A] = np.sin(np.linspace(0, np.pi / 2, A)) ** 2; e[-R:] *= np.cos(np.linspace(0, np.pi / 2, R)) ** 2; return e

def pad(m, d, bright=1.):                       # 暖的长音：多支轻微失谐，泛音随时间呼吸
    n = int(d * SR); t = np.arange(n) / SR; o = np.zeros((n, 2))
    for ch in (0, 1):
        for det in (-.07, .0, .06):
            f = hz(m + det + ch * .015); ph = rng.uniform(0, 6.28)
            for k in range(1, 9): o[:, ch] += np.sin(2 * np.pi * f * k * t + ph * k + .4 * np.sin(.31 * t * k + ch)) * np.exp(-(k - 1) * (.95 - .30 * bright)) / k ** .3 * (.8 + .2 * np.sin(.5 * t + k))
    return o * env(n, min(1.4, d * .3), min(2., d * .45))[:, None] * .05

def pluck(m, d=3.2, damp=.996):                 # 拨弦（筝的感觉）：Karplus-Strong
    P = int(SR / hz(m)); b = band(rng.uniform(-1, 1, P * 4), 80, 5200)[:P]; n = int(d * SR); o = np.empty(n); r = int(np.ceil(n / P)); cur = b
    for k in range(r):
        o[k * P:(k + 1) * P] = cur[:max(0, min(P, n - k * P))]; cur = damp * (.5 * cur + .5 * np.roll(cur, 1))
    return o * np.minimum(1, np.arange(n) / 60) * env(n, .001, .5) * .55

def drum(f=52, d=1.6, hit=.5):                  # 大鼓
    n = int(d * SR); t = np.arange(n) / SR; ph = 2 * np.pi * np.cumsum(f * (1 + 1.3 * np.exp(-t * 34))) / SR
    return np.sin(ph) * np.exp(-t * 3.3) + .35 * np.sin(2.02 * ph) * np.exp(-t * 6) + hit * band(rng.normal(size=n), 120, 1800) * np.exp(-t * 48)

def swell(d, peak, lo=60, hi=900):              # 涌起的水声
    n = int(d * SR); k = np.linspace(0, 1, n); e = np.where(k < peak, (k / peak) ** 2.2, ((1 - k) / (1 - peak)) ** 1.6)
    return np.stack([band(rng.normal(size=n), lo, hi), band(rng.normal(size=n), lo, hi)], 1) * e[:, None]

def lap(d=1.1):                                 # 水拍船板
    n = int(d * SR); t = np.arange(n) / SR; return band(rng.normal(size=n), 250, 1500) * (np.minimum(1, t / .09) * np.exp(-t * 5)) * .5

# ---- 音乐：D 都节音阶（D Eb G A Bb），前面空，中段推进，浪墙前收声，结尾回到开头的动机
def chord(t, d, ms, g=1., br=1.):
    for m in ms: add(mus, t, pad(m, d, br), g)
chord(0, 3.4, [38, 50, 57], .9, .4); chord(2.5, 4.2, [38, 45, 51], .8, .3)
for t, d, ms in [(5.5, 4.6, [38, 50, 57, 62]), (9.3, 4.6, [43, 50, 55, 62]), (13.2, 4.6, [46, 53, 58, 62]), (17.2, 4.8, [43, 50, 58, 62]), (21.4, 4.8, [38, 50, 57, 65]), (25.6, 4.8, [39, 51, 55, 63]), (29.8, 4.8, [43, 50, 55, 62, 67]), (34.1, 4.8, [45, 52, 57, 64, 69]), (38.4, 4.4, [46, 53, 58, 65]), (42.2, 4.8, [48, 55, 60, 67, 72]), (46.6, 4.2, [50, 57, 62, 69, 74])]:
    chord(t, d, ms, .82 + .010 * max(0, t - 20), .5 + .012 * t)
chord(55.1, 5, [38, 45, 50, 57], 1.0, .8); chord(59.4, 5., [43, 50, 55, 62], .85, .5); chord(63.4, 4.6, [38, 50, 57, 62], .85, .45)
motif = [(0.35, 74), (1.05, 75), (1.75, 69)]
for t, m in motif: add(mus, t, pluck(m), .55, .2)
for t, m in [(5.8, 62), (6.6, 69), (7.4, 67), (9.5, 70), (10.4, 69), (11.6, 62), (13.7, 65), (14.8, 74), (15.9, 70), (17.5, 67), (18.5, 70), (19.6, 74)]: add(mus, t, pluck(m), .42, rng.uniform(-.4, .4))
beat, t = .62, 21.8                             # 中段脉冲：越到后面越密，对应“越挤越高”
SC = [62, 63, 67, 69, 70, 74, 75, 79, 81, 82]; k = 0
while t < 50.2:
    dens = 1 if t < 30 else 2 if t < 42.2 else 3
    for j in range(dens): add(mus, t + j * beat / dens, pluck(SC[(k * 3 + j * 2) % (5 + dens)] + (12 if t > 46.6 and j == 0 else 0), 1.6, .992), .20 + .004 * (t - 21), .5 * np.sin(k * 1.3 + j))
    if k % 2 == 0: add(mus, t, drum(48, 1.1, .2), .10 + .006 * (t - 21))
    t += beat; k += 1
for t, m in [(59.8, 74), (60.6, 75), (61.4, 69), (63.8, 74), (64.6, 75), (65.4, 69), (66.3, 62)]: add(mus, t, pluck(m, 4), .5, .15)

# ---- 音效
bed = lambda a, b, lo, hi, g: add(sfx, a, np.stack([band(rng.normal(size=int((b - a) * SR)), lo, hi) for _ in (0, 1)], 1) * (env(int((b - a) * SR), .35, .5) * (.7 + .3 * np.sin(np.arange(int((b - a) * SR)) / SR * 1.3)))[:, None], g)
bed(0, 2.7, 150, 1300, .075); bed(2.4, 5.8, 300, 2600, .030); bed(5.4, 13.4, 120, 1100, .060); bed(13.1, 21.6, 40, 260, .16); bed(21.4, 50.5, 40, 200, .10); bed(59.3, 68, 150, 1300, .070)
for t in (0.2, 1.3, 6.1, 14.2, 16., 60.2, 62.3, 64.2, 66.2): add(sfx, t, lap(), .22, rng.uniform(-.5, .5))
add(sfx, 2.5, drum(44, 2.4, .8), .85)                                                      # 村子没了
add(sfx, 9.2, swell(4.2, .62, 35, 170), .40); add(sfx, 13.2, swell(1.2, .4, 200, 2400), .10)  # 海啸从船底过：只有低频
add(sfx, 30.7, swell(1.3, .3, 500, 3600), .07)
for j in range(9): add(sfx, 30.9 + j * .28, band(rng.normal(size=int(.16 * SR)), 500, 2600) * np.exp(-np.arange(int(.16 * SR)) / SR * 26), .05, -.5 + j * .1)
add(sfx, 34.2, swell(4.4, .9, 60, 700), .16); add(sfx, 42.2, swell(4.9, .87, 60, 1300), .26)
for t in (7., 14.5, 18.3, 46.7): add(sfx, t, pluck(86, .8, .98), .12, .3)
add(sfx, 50.6, swell(4.6, .93, 28, 420), 1.05); add(sfx, 51.2, swell(4.0, .95, 300, 3800), .20)   # 浪墙：音乐停，只剩轰鸣
add(sfx, 55.1, drum(38, 3., .9), 1.0); add(sfx, 55.2, swell(3.6, .55, 80, 1700), .20)
add(sfx, 60.3, swell(2.6, .45, 35, 170), .30)                                              # 同一个低频，船又被托起一次

def reverb(x, sec=2.8, mixv=.3):
    n = int(sec * SR); ir = np.stack([band(rng.normal(size=n), 160, 5200) * np.exp(-np.arange(n) / SR * 6.9 / sec) for _ in (0, 1)], 1); ir /= np.sqrt((ir ** 2).sum(0)); L = 1 << int(np.ceil(np.log2(len(x) + n)))
    return x * (1 - mixv * .4) + np.fft.irfft(np.fft.rfft(x, L, axis=0) * np.fft.rfft(ir, L, axis=0), L, axis=0)[:len(x)] * mixv
duck = np.ones(N); a, b, c = int(50.2 * SR), int(50.7 * SR), int(55.05 * SR); duck[a:b] = np.linspace(1, 0, b - a); duck[b:c] = 0   # 浪墙前音乐全收
M = reverb(mus, 3.2, .42) * duck[:, None]; S = reverb(sfx, 1.8, .16)
low = lambda x, f: np.stack([band(x[:, i], f, 20000) for i in (0, 1)], 1)
Y = low(M / np.sqrt((M ** 2).mean()) * .085 + S / np.sqrt((S ** 2).mean()) * .080, 28)
Y *= np.minimum(1, T / .02)[:, None] * np.clip((D - T) / 1.1, 0, 1)[:, None] ** .8
Y = np.tanh(Y / np.abs(Y).max() * 1.5) / np.tanh(1.5) * .89
w = wave.open(str(Path(__file__).with_name("build") / "score.wav"), "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((Y * 32767).astype("<i2").tobytes()); w.close()
print("每4秒响度dB:", [round(float(20 * np.log10(np.sqrt((Y[int(t * SR):int((t + 4) * SR)] ** 2).mean()) + 1e-9)), 1) for t in range(0, 68, 4)])
