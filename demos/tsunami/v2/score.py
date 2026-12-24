#!/usr/bin/env python3
"""配乐和音效全部用代码合成（numpy），时间点和 v2/main.js 一致。输出 build/score_v2.wav（48k 立体声）。"""
import wave
from pathlib import Path
import numpy as np
SR, D = 48000, 21.6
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

chord = lambda t, d, ms, g=1., br=1.: [add(mus, t, pad(m, d, br), g) for m in ms]
bed = lambda a, b, lo, hi, g: add(sfx, a, np.stack([band(rng.normal(size=int((b - a) * SR)), lo, hi) for _ in (0, 1)], 1) * (env(int((b - a) * SR), .4, .6) * (.7 + .3 * np.sin(np.arange(int((b - a) * SR)) / SR * 1.3)))[:, None], g)
# 镜头一：静 → 沉入水下
chord(0, 4.4, [38, 50, 57], .9, .4); chord(3.3, 4.4, [43, 50, 55, 62], .9, .3); chord(6.6, 3.8, [46, 53, 58, 65], 1., .6)
for t, m in [(.35, 74), (1.05, 75), (1.75, 69), (4.2, 62), (5.1, 67), (6.8, 70), (7.7, 74), (8.6, 69)]: add(mus, t, pluck(m, 4), .52, .2)
bed(0, 4.6, 150, 1300, .075); bed(3.4, 9.9, 35, 240, .20)
for t in (.2, 1.4, 2.6): add(sfx, t, lap(), .22, rng.uniform(-.5, .5))
add(sfx, 3.0, swell(3.2, .55, 90, 1100), .20); add(sfx, 3.4, drum(40, 2.6, .2), .5); add(sfx, 6.2, swell(3.2, .55, 30, 150), .45)
# 镜头二：脉冲渐密
chord(9.6, 3.4, [38, 50, 57, 65], .9, .7); chord(12.6, 3.4, [45, 52, 57, 64, 69], 1.05, .9); add(sfx, 9.6, drum(48, 1.6, .5), .5)
SC = [62, 63, 67, 69, 70, 74, 75, 79]; t, k = 9.75, 0
while t < 15.3:
    n = 2 if t < 12.6 else 4
    for j in range(n): add(mus, t + j * .62 / n, pluck(SC[(k * 3 + j * 2) % 8] + (12 if t > 13.4 and j == 0 else 0), 1.6, .992), .24 + .02 * (t - 9.6), .5 * np.sin(k * 1.3 + j))
    if k % 2 == 0: add(mus, t, drum(48, 1.1, .2), .16 + .02 * (t - 9.6))
    t += .62; k += 1
add(sfx, 11.2, swell(4.4, .88, 70, 1500), .24)
# 镜头三：音乐全收，只剩轰鸣，结尾一声
add(sfx, 15.8, drum(36, 3., .8), .9); add(sfx, 15.7, swell(5.9, .86, 26, 420), 1.15); add(sfx, 16.2, swell(5.4, .90, 300, 4200), .26); add(mus, 16.4, pluck(62, 4), .3); add(mus, 18.6, pluck(63, 4), .3)
def reverb(x, sec=2.8, mixv=.3):
    n = int(sec * SR); ir = np.stack([band(rng.normal(size=n), 160, 5200) * np.exp(-np.arange(n) / SR * 6.9 / sec) for _ in (0, 1)], 1); ir /= np.sqrt((ir ** 2).sum(0)); L = 1 << int(np.ceil(np.log2(len(x) + n)))
    return x * (1 - mixv * .4) + np.fft.irfft(np.fft.rfft(x, L, axis=0) * np.fft.rfft(ir, L, axis=0), L, axis=0)[:len(x)] * mixv
duck = np.ones(N); a, b = int(15.3 * SR), int(15.8 * SR); duck[a:b] = np.linspace(1, .55, b - a); duck[b:] = .55
M = reverb(mus, 3.2, .42) * duck[:, None]; S = reverb(sfx, 1.8, .16)
low = lambda x, f: np.stack([band(x[:, i], f, 20000) for i in (0, 1)], 1)
Y = low(M / np.sqrt((M ** 2).mean()) * .085 + S / np.sqrt((S ** 2).mean()) * .075, 28)
Y *= np.minimum(1, T / .02)[:, None] * np.clip((D - T) / .9, 0, 1)[:, None] ** .8
Y = np.tanh(Y / np.abs(Y).max() * 1.6) / np.tanh(1.6) * .89
w = wave.open(str(Path(__file__).parents[1] / "build" / "score_v2.wav"), "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((Y * 32767).astype("<i2").tobytes()); w.close()
