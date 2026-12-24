#!/usr/bin/env python3
"""同一道海啸，两种海岸：只改变海湾宽度。一维浅水方程（变宽度、有限体积、干湿边界）。
输出 build/sim.js：两组水面剖面随时间的变化，供 film.js 直接画。
地形是示意：32 公里外水深 200 米，匀坡到岸边 5 米，再上陆地。"""
import json, sys
from pathlib import Path
import numpy as np
g, L, LAND = 9.81, 32000., 1500.
dx = float(sys.argv[1]) if len(sys.argv) > 1 else 10.
x = np.arange(-4000, L + LAND, dx) + dx / 2          # 0 = 渔船位置，L = 海岸线
z = np.where(x < 0, -200., np.where(x < L, -200 + 200 * x / L, (x - L) * .03))
AMP, T = .4, 600.                                          # 船底浪高 0.4 米；周期 10 分钟

def width(kind):
    if kind == "flat": return np.ones_like(x)
    s = np.clip((x - (L - 9000)) / 9000, 0, 1)              # 最后 9 公里，从 1 收到 0.12
    return 1 - .88 * (s * s * (3 - 2 * s))

def run(kind, t_end=2300., out=5.):
    b = width(kind); bf = np.r_[b[0], (b[1:] + b[:-1]) / 2, b[-1]]
    H = np.maximum(0, -z); q = np.zeros_like(H); t = 0; nxt = 0; F = []
    runup = 0
    def ghost(H, q, t):
        # 左边界：送入一个正弦脉冲
        c = np.sqrt(g * 200); eta = AMP * np.sin(np.pi * t / (T / 2)) ** 2 if t < T / 2 else 0
        He = 200 + eta; ue = 2 * (np.sqrt(g * He) - c)
        return (np.r_[He, H, H[-1]], np.r_[He * ue, q, 0], np.r_[z[0], z, z[-1]])
    while t < t_end:
        u = np.where(H > 1e-3, q / np.maximum(H, 1e-3), 0)
        dt = min(.45 * dx / (np.abs(u) + np.sqrt(g * H)).max(), nxt - t if nxt > t else 9)
        if nxt <= t:
            eta = np.where(H > .02, H + z, np.nan); F.append(eta.copy()); nxt += out
            wet = (H > .05) & (x > L); runup = max(runup, (H + z)[wet].max() if wet.any() else 0); continue   # 爬高 = 陆地上水面到过的最高处
        Hg, qg, zg = ghost(H, q, t)
        ug = np.where(Hg > 1e-3, qg / np.maximum(Hg, 1e-3), 0)
        zf = np.maximum(zg[:-1], zg[1:])
        HL = np.maximum(0, Hg[:-1] + zg[:-1] - zf); HR = np.maximum(0, Hg[1:] + zg[1:] - zf)
        uL, uR = ug[:-1], ug[1:]; cL, cR = np.sqrt(g * HL), np.sqrt(g * HR)
        sL = np.minimum(np.minimum(uL - cL, uR - cR), 0); sR = np.maximum(np.maximum(uL + cL, uR + cR), 0)
        w = np.maximum(sR - sL, 1e-9)
        f1 = (sR * HL * uL - sL * HR * uR + sL * sR * (HR - HL)) / w
        f2 = (sR * (HL * uL ** 2 + g * HL ** 2 / 2) - sL * (HR * uR ** 2 + g * HR ** 2 / 2) + sL * sR * (HR * uR - HL * uL)) / w
        Hn = H - dt / dx * (bf[1:] * f1[1:] - bf[:-1] * f1[:-1]) / b
        S = bf[1:] * (f2[1:] - g * HL[1:] ** 2 / 2) - bf[:-1] * (f2[:-1] - g * HR[:-1] ** 2 / 2)
        qn = q - dt / dx * S / b
        H = np.maximum(0, Hn); q = np.where(H > 1e-3, qn, 0)
        un = np.where(H > 1e-3, q / np.maximum(H, 1e-3), 0)
        q = q / (1 + dt * g * .025 ** 2 * np.abs(un) / np.maximum(H, .05) ** (4 / 3))   # 曼宁摩擦
        t += dt
    return np.array(F), runup

# 静水检验：没有浪时水面必须纹丝不动
A = AMP; AMP = 0.
F0, _ = run("bay", 300); print("静水误差（米）:", float(np.nanmax(np.abs(F0[-1][x < L - 200]))))
AMP = A
res = {}
for k in ("flat", "bay"):
    F, r = run(k); at = lambda X: float(np.nanmax(F[:, np.argmin(np.abs(x - X))]))
    res[k] = (F, r); print(k, "船底峰值 %.2f m" % at(0), "离岸10km %.2f" % at(L - 10000), "离岸2km %.2f" % at(L - 2000), "岸线 %.2f" % at(L - 60), "爬高 %.2f m" % r)
print("放大倍数", round(res["bay"][1] / res["flat"][1], 1))
sel = slice(0, None, max(1, round(160 / dx)))
if len(sys.argv) > 1: sys.exit()          # 只做收敛检查，不写文件
js = dict(x=[round(v) for v in x[sel]], z=[round(float(v), 2) for v in z[sel]], b=[round(float(v), 3) for v in width("bay")[sel]], dt=5, L=L,
          **{k: [[None if np.isnan(v) else round(float(v), 3) for v in f[sel]] for f in res[k][0]] for k in res}, run={k: round(res[k][1], 1) for k in res})
Path(__file__).with_name("build").mkdir(exist_ok=True)
Path(__file__).with_name("build").joinpath("sim.js").write_text("window.SIM=" + json.dumps(js, separators=(",", ":")))
