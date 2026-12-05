"""《国考 7 年来首次降温？》时间线（用户即梦配音，去掉底乐后 1.15 倍）。

时间线：旁白第一句直接开场（黄金 5 秒）→ 整条配音（1 份），中间插 4 段原声 → 片尾署名。
画面由 film4/storyboard.py 驱动；这里只管时间线、字幕、混音。
用法：cd film && VL_OUT=/home/user/guokao_film python3 full.py   → full/mix.wav
"""
import json, os, re, subprocess
import render as R

PROJ = R.PROJ
OUT = os.path.join(os.environ.get('VL_OUT', '/home/user/guokao_film'), 'full')
os.makedirs(OUT, exist_ok=True)
VOD = os.path.join(PROJ, '配音', os.environ.get('GK_VO', 'v1_x1.15'))
PARTS = (1,)
VO = {p: os.path.join(VOD, f'narrator_part{p}.mp3') for p in PARTS}

# ---------------- 素材（央视网 + 抖音新闻账号 / 网友实拍，见 素材/来源表.md）----------------
V = {k: f'video/{k}_C.mp4' for k in ['KUN', 'GZU', 'ZHANG', 'JIMU', 'BKH', 'JCX', 'JCG', 'LIB', 'CCX', 'BM', 'SD', 'DZ']}

VO_LEN = {p: float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', VO[p]],
                                  capture_output=True, text=True).stdout) for p in PARTS}
byp = {p: [] for p in PARTS}
for x in json.load(open(os.path.join(VOD, 'lines_aligned.json'))):
    byp[x['part']].append(x)
IDX = {p: list(range(1, len(byp[p]) + 1)) for p in PARTS}


def silences(part, min_len=0.12):
    import librosa, numpy as np
    y, sr = librosa.load(VO[part], sr=16000, mono=True)
    r = librosa.feature.rms(y=y, frame_length=400, hop_length=160)[0]
    db = 20 * np.log10(r + 1e-7); thr = db.max() - 38
    out, st = [], None
    for i, q in enumerate(db < thr):
        if q and st is None: st = i
        if (not q or i == len(db) - 1) and st is not None:
            if (i - st) * 0.01 >= min_len: out.append((st * 0.01, i * 0.01))
            st = None
    return out


for p in PARTS:      # 句子边界吸到真实停顿上
    L = byp[p]
    sil = silences(p)
    for i in range(len(L) - 1):
        e, s2 = L[i]['end'], L[i + 1]['start']
        cand = [(a0, b0) for a0, b0 in sil if a0 <= max(e, s2) + 0.6 and b0 >= min(e, s2) - 0.6]
        if cand:
            a0, b0 = min(cand, key=lambda z: abs((z[0] + z[1]) / 2 - (e + s2) / 2))
            L[i]['end'], L[i + 1]['start'] = a0, b0


def line(p, i):
    return byp[p][IDX[p].index(i)]


# 原声：(份, 句) 之后插入：(素材键, 原片起, 原片止, 中文字幕, 原话, 画面标签)；剪接点在两句之间静音的中点
BITES = {
    (1, 5): ('BM', 10.40, 15.52, '“最热岗位是吉林出入境边防检查总站，一个只招一人的职位，5840人。”', '', '第一现场 · 报名截止当天的统计 · 2026-10-24'),
    (1, 19): ('CCX', 19.95, 30.10, '“270.4万人参加考试，参考率约为88.6%，参加考试人数与录用计划数之比约为76比1。”', '', '央视新闻 · 2026-11-30'),
    (1, 31): ('SD', 13.95, 22.98, '“两个条件相近的岗位，一个显示几十人报名，一个显示上百人报名，不少人都会下意识避开后者。可如果这些数字是人为制造出来的呢？”', '', '闪电新闻 · 主播说 · 2026-11'),
    (1, 37): ('SD', 39.05, 46.55, '“所谓围岗，说白了，就是利用考生对数据的信任和对竞争的焦虑，在公开透明的报名机制里打心理战。”', '', '闪电新闻 · 主播说 · 2026-11'),
}
VERT = {'BM', 'SD'}
CUT = {p: [] for p in PARTS}
for (p, i), b in BITES.items():
    nxt = IDX[p][IDX[p].index(i) + 1]
    CUT[p].append(((line(p, i)['end'] + line(p, nxt)['start']) / 2, i, b))

# ---------------- 时间线 ----------------
COLD, TITLE, GAP, BGAP = 0.0, 0.0, 0.25, 0.30
PIECES = []    # ('vo', 份, 源起, 源止, 全片起) / ('bite', 键, 源起, 源止, 全片起, 中文, 原话, 标签)
t = 0.0
for p in PARTS:
    a = 0.0
    for c, i, (key, b0, b1, zh, en, lab) in sorted(CUT[p]):
        PIECES.append(('vo', p, a, c, t)); t += c - a + BGAP
        PIECES.append(('bite', key, b0, b1, t, zh, en, lab)); t += b1 - b0 + BGAP
        a = c
    PIECES.append(('vo', p, a, VO_LEN[p], t)); t += VO_LEN[p] - a + GAP
END_START, END_LEN = t + 0.4, 5.0
TOTAL = END_START + END_LEN


def g(part, s):
    for pc in PIECES:
        if pc[0] == 'vo' and pc[1] == part and pc[2] <= s < pc[3] + 1e-6:
            return pc[4] + s - pc[2]
    last = [pc for pc in PIECES if pc[0] == 'vo' and pc[1] == part][-1]
    return last[4] + s - last[2]


def L0(p, i):
    return g(p, line(p, i)['start'])


def L1(p, i):
    return g(p, line(p, i)['end'])


# ---------------- 字幕 ----------------
NUM = [('二十六点八万', '26.8万'), ('近二十七万', '近27万'), ('十一月二十九号', '11月29号'), ('六千多人', '6000多人'), ('七十四个人', '74个人'), ('七十六个人', '76个人'),
       ('三百七十一点八万', '371.8万'), ('三百四十五万', '345万'), ('三点五七万', '3.57万'), ('两千四百人', '2400人'), ('九十八比一', '98:1'), ('九十七比一', '97:1'),
       ('两百四十八个', '248个'), ('十万多个', '10万多个'), ('两百七十点四万', '270.4万'), ('百分之八十八点六', '88.6%'), ('一点二个百分点', '1.2个百分点'),
       ('三千四百人', '3400人'), ('二零二四到二零二五年', '2024到2025年'), ('五千多份', '5000多份'), ('七百多次', '700多次'), ('二零二五年二月', '2025年2月'),
       ('二零二五年底', '2025年底'), ('几千比一', '几千比一'), ('两点六九万', '2.69万'), ('两点四六万', '2.46万'), ('三十八岁', '38岁'), ('四十三岁', '43岁'),
       ('三十五到三十八岁', '35到38岁'), ('七年', '7年')]


def disp(s):
    for a, b in NUM:
        s = s.replace(a, b)
    return re.sub(r'\s+', ' ', s).strip()


def chunks(text, maxn=17):
    parts = [x for x in re.split(r'(?<=[，、：；。？！—])', text) if x]
    out, cur = [], ''
    for p in parts:
        if cur and len(cur) + len(p) > maxn:
            out.append(cur); cur = p
        else:
            cur += p
    out += [cur] if cur else []
    res = []
    for c in out:      # 还超长的（没有标点可断）对半切
        while len(c.rstrip('，、：；。—')) > maxn + 3:
            k = len(c) // 2; res.append(c[:k]); c = c[k:]
        res.append(c)
    return res


def build_subs():
    subs = []
    for p in PARTS:
        L = byp[p]
        for i, x in enumerate(L):
            a, b = g(p, x['start']), g(p, x['end']) + 0.15
            for pc in PIECES:          # 句子起点落进原声段 / 跨过原声的，挪到原声之后
                if pc[0] == 'bite' and (pc[4] - 0.05 <= a < pc[4] + pc[3] - pc[2] + BGAP or a < pc[4] < b - 1.0):
                    a = pc[4] + pc[3] - pc[2] + BGAP
            if i + 1 < len(L):
                b = min(b, g(p, L[i + 1]['start']) - 0.05)
            cs = chunks(disp(x['text']))
            n = sum(len(c) for c in cs)
            tt = a
            for c in cs:
                d = (b - a) * len(c) / n
                subs.append((tt, tt + d, c.rstrip('，、：；—')))
                tt += d
    for pc in PIECES:
        if pc[0] == 'bite':
            zh, d = pc[5], pc[3] - pc[2]          # 原声是中文：拆成几行依次出
            cs = chunks(zh.strip('“”'), 17); n = sum(len(c) for c in cs); tt = pc[4]
            for k, c in enumerate(cs):
                dd = d * len(c) / n
                subs.append((tt, tt + dd, ('“' if k == 0 else '') + c.rstrip('，；。、') + ('”' if k == len(cs) - 1 else ''))); tt += dd
    return sorted(subs)


# ---------------- 声音 ----------------
def build_audio(path):
    import score
    speech = []
    for pc in PIECES:
        if pc[0] == 'vo':
            speech.append((VO[pc[1]], pc[2], pc[3], pc[4], -16.0, True))
        else:
            speech.append((R.src_path(V[pc[1]]), pc[2], pc[3], pc[4], -17.5, False))
    SA, SB = R.src_path('audio/suno/suno_a.mp3'), R.src_path('audio/suno/suno_b.mp3')
    BARS = json.load(open(R.src_path('audio/suno/bars.json')))

    def snap(seglist):
        out = []
        for pth, a, b in seglist:
            bars = BARS['suno_a' if pth == SA else 'suno_b']['bars']
            f = lambda x: min(bars, key=lambda y: abs(y - x)) if min(abs(y - x) for y in bars) < 0.4 else x
            out.append((pth, f(a), f(b)))
        return out
    T = TOTAL
    t2, t3 = L0(1, 22), L0(1, 44)          # 第二段：少掉的人去哪了（围岗）；第三段：三个现实变化
    cues = [dict(segments=snap([(SA, 19.4, 67.4), (SA, 38.6, 67.4), (SA, 19.4, 67.4)]), start=0.0, end=t2, level=-11, fade_in=0.2),
            dict(segments=snap([(SB, 67.3, 125.0), (SB, 67.3, 125.0)]), start=t2, end=t3, level=-12),
            dict(segments=snap([(SA, 0.16, 67.4), (SA, 134.6, 162.4)]), start=t3, end=T - 0.2, level=-12, align='end', fade_out=1.5)]
    for c in cues[:-1]:
        c['fade_out'] = 0.8
        c.setdefault('fade_in', 0.35)
    drops = []
    for pc in PIECES:
        if pc[0] == 'bite':
            drops.append((pc[4] - 0.3, pc[4] + pc[3] - pc[2] + 0.3, 0.3, 0.3, 0.7))
    drops += [(L0(1, 4) - 0.3, L1(1, 4) + 0.5, 0.2, 0.35, 0.9),        # 局外人替他们高兴早了
              (L0(1, 66) - 0.3, L1(1, 67) + 0.3, 0.3, 0.5, 0.6)]      # 结尾两句
    score.build_mix(path, TOTAL, speech, cues, drops, [])


if __name__ == '__main__':
    build_audio(os.path.join(OUT, 'mix.wav'))
    json.dump([list(pc[:5]) for pc in PIECES], open(os.path.join(OUT, 'pieces.json'), 'w'), ensure_ascii=False)
    print('total', round(TOTAL, 2), 'bites', sum(1 for pc in PIECES if pc[0] == 'bite'))
