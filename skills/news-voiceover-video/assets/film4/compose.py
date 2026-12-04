"""闲鱼个税整片合成（沿用《Anthropic》v4 引擎）：按 storyboard.json 逐镜头 底层视频 + 网页图层 → 小段 mp4（有缓存）→ 拼接 → 加颗粒 → 竖屏外框、字幕、v3 的混音。

用法：cd film4 && python3 storyboard.py && python3 compose.py [进程数]
- 每个镜头的缓存名 = 序号 + 内容哈希（时长、底层、图层参数、插画视频是否已到），改了哪个只重渲哪个。
- 网页截帧由 shoot.mjs batch 在后台逐镜头进行，这里截完一个就合成一个、删掉帧，磁盘只留几个镜头的帧。
"""
import os, sys, json, hashlib, subprocess, shutil, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'film'))
os.environ.setdefault('VL_OUT', '/home/user/xianyu_film')
import render as R
import full as Fu
from frame import build as build_frame
from PIL import Image, ImageDraw, ImageFilter

OUT = os.path.join(os.environ['VL_OUT'], os.environ.get('UW_VER', 'v1')); SEG = os.path.join(OUT, 'seg'); TMP = os.path.join(OUT, 'tmp')
for d in (SEG, TMP): os.makedirs(d, exist_ok=True)
V = Fu.V
OLD = ['illus/I01_a.png'] + [f'illus/I{n:02d}.png' for n in range(2, 13)]      # 插画视频没到时的占位
COLD = [('BBG', 0.0, 1.3), ('FORBES', 0.5, 1.35), ('CHART', 4.0, 1.3), ('ARREST', 4.0, 1.3), ('BELL', 2.0, 1.5)]


def ground(path):
    im = Image.new('RGB', (1920, 1080), (13, 10, 9)); d = ImageDraw.Draw(im, 'RGBA')
    for x0, w, a in [(-300, 520, 140), (380, 260, 90), (1250, 640, 115)]:
        d.polygon([(x0, 0), (x0 + w, 0), (x0 + w + 900, 1080), (x0 + 900, 1080)], fill=(196, 96, 40, int(a * .8)))
    im = im.filter(ImageFilter.GaussianBlur(40)); d = ImageDraw.Draw(im, 'RGBA')
    for x in range(0, 1920, 48): d.line([(x, 0), (x, 1080)], fill=(255, 240, 220, 12))
    for y in range(0, 1080, 48): d.line([(0, y), (1920, y)], fill=(255, 240, 220, 12))
    im.save(path, quality=92)


def bg_clip(out, bg, d, i):
    kind = bg[0]
    if kind == 'clip':
        R.seg_clip(out, V[bg[1]], bg[2], d, zoom=(1.12, 1.16) if bg[1] in ('HBO', 'SAL_HBO') else (1.0, 1.06))   # HBO 素材放大裁掉角上的时间码
    elif kind == 'framed':
        g = os.path.join(OUT, 'ground.jpg')
        if not os.path.exists(g): ground(g)
        vf = (f"[1:v]scale=1560:-2,setsar=1,pad=iw+40:ih+40:20:20:color=0xEFE6D2,format=rgba,rotate=-1.5*PI/180:c=none:ow=rotw(iw):oh=roth(ih)[v];"
              f"[0:v]scale=1920:1080,zoompan=z='1+0.0006*on':d=1:s=1920x1080:fps=30[b];[b][v]overlay=(W-w)/2:(H-h)/2-10,format=yuv420p[o]")
        R.ff(['-loop', '1', '-t', f'{d}', '-i', g, '-ss', f'{bg[2]}', '-t', f'{d}', '-i', R.src_path(V[bg[1]]), '-f', 'lavfi', '-t', f'{d}', '-i', 'anullsrc=r=48000:cl=stereo',
              '-filter_complex', vf, '-map', '[o]', '-map', '2:a', '-t', f'{d}'] + R.ENC + R.AENC + [out])
    elif kind == 'multi':      # 一句话里切 2–3 个画面（同一条或几条新闻片段的不同入点）
        parts, n = [], len(bg[1])
        for k, (key, t_in) in enumerate(bg[1]):
            o = os.path.join(TMP, f'm{i}_{k}.mp4'); R.seg_clip(o, V[key], t_in, round(d / n, 4) if k < n - 1 else round(d - (n - 1) * round(d / n, 4), 4), zoom=(1.12, 1.16) if key in ('HBO', 'SAL_HBO') else (1.0, 1.05)); parts.append(o)
        R.concat(parts, out)
    elif kind == 'vframe':     # 竖版素材：模糊铺底 + 中间一张纸边竖卡
        vf = ("[0:v]split[a][b];[a]scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,boxblur=28:2,eq=brightness=-0.22:saturation=0.7[bg];"
              "[b]scale=-2:920,setsar=1,pad=iw+28:ih+28:14:14:color=0xEFE6D2,format=rgba,rotate=-1.2*PI/180:c=none:ow=rotw(iw):oh=roth(ih)[fg];"
              "[bg][fg]overlay=(W-w)/2:(H-h)/2,fps=30,tpad=stop_mode=clone:stop_duration=15,format=yuv420p[o]")
        R.ff(['-ss', f'{bg[2]}', '-t', f'{d}', '-i', R.src_path(V[bg[1]]), '-f', 'lavfi', '-t', f'{d}', '-i', 'anullsrc=r=48000:cl=stereo',
              '-filter_complex', vf, '-map', '[o]', '-map', '1:a', '-t', f'{d}'] + R.ENC + R.AENC + [out])
    elif kind == 'illus':
        mp4, png = R.src_path(f'illus_v2/{bg[1]}.mp4'), R.src_path(f'illus_v2/{bg[1]}.png')
        opt = bg[2] if len(bg) > 2 else {}
        if os.path.exists(mp4) and opt.get('src_max'):          # 视频后段不能用：前 src_max 秒正常放，接这一帧的定格慢推
            m = opt['src_max']; a1, a2 = os.path.join(TMP, 'pa.mp4'), os.path.join(TMP, 'pb.mp4'); fr = os.path.join(TMP, 'pf.png')
            illus_clip(a1, mp4, m, 1.0); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{m}', '-i', mp4, '-frames:v', '1', fr], check=True)
            R.seg_still(a2, fr, d - m, zoom=(1.04, 1.14), label=None); R.concat([a1, a2], out)
        elif os.path.exists(mp4):
            illus_clip(out, mp4, d, max(1.0, d / 4.95))        # 镜头比 5 秒长：放慢补齐，不定格
        else:
            R.seg_still(out, f'illus_v2/{bg[1]}.png' if os.path.exists(png) else OLD[i % len(OLD)], d, zoom=(1.0, 1.16), label=None)
    elif kind == 'cold':
        parts = []
        for k, (key, t_in, dd) in enumerate(bg[1]):     # 快切：每个画面从 1.10 快速推回 1.00（冲击感）
            o = os.path.join(TMP, f'cold{k}.mp4'); R.seg_clip(o, V[key], t_in, dd, zoom=(1.10, 1.0)); parts.append(o)
        R.concat(parts, out)
    else:   # ground：底下垫黑，网页图层是不透明的
        R.ff(['-f', 'lavfi', '-t', f'{d}', '-i', 'color=c=black:s=1920x1080:r=30', '-f', 'lavfi', '-t', f'{d}', '-i', 'anullsrc=r=48000:cl=stereo',
              '-map', '0:v:0', '-map', '1:a', '-t', f'{d}'] + R.ENC + R.AENC + [out])


def illus_clip(out, mp4, d, slow):
    """图生视频：静音、按需放慢、轻推 1.00→1.04、轻调色。"""
    vf = (f"setpts={slow}*PTS,fps=30,scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,setsar=1,"
          f"scale=w='trunc(1920*(1+0.04*t/{d})/2)*2':h=-2:eval=frame,crop=1920:1080,eq=contrast=1.04:saturation=0.95,tpad=stop_mode=clone:stop_duration=3,format=yuv420p")
    R.ff(['-i', mp4, '-f', 'lavfi', '-t', f'{d}', '-i', 'anullsrc=r=48000:cl=stereo', '-vf', vf, '-map', '0:v:0', '-map', '1:a', '-t', f'{d}'] + R.ENC + R.AENC + [out])


def key(i, s):
    have = s['bg'][0] == 'illus' and os.path.exists(R.src_path(f"illus_v2/{s['bg'][1]}.mp4"))
    parts = [s, have, os.path.getmtime(os.path.join(HERE, 'index.html'))]
    if s['bg'][0] == 'illus':
        parts.append('slow-v2')          # 插画镜头改成放慢补齐（不定格）后的新缓存
    h = hashlib.md5(json.dumps(parts, sort_keys=True).encode()).hexdigest()[:8]
    return f'{i:03d}_{h}'


def main(workers=4):
    SB = json.load(open(os.path.join(HERE, 'storyboard.json')))
    shots = SB['shots']
    names = [key(i, s) for i, s in enumerate(shots)]
    todo = [i for i, n in enumerate(names) if not os.path.exists(os.path.join(SEG, n + '.mp4'))]
    print(f'镜头 {len(shots)} 个，要渲染 {len(todo)} 个', flush=True)
    if todo:
        jobs = [[shots[i]['a'], shots[i]['b'], os.path.join(TMP, names[i])] for i in todo]
        jf = os.path.join(TMP, 'jobs.json'); json.dump(jobs, open(jf, 'w'))
        node = subprocess.Popen(['node', 'shoot.mjs', 'batch', jf, str(workers)], cwd=HERE, stdout=subprocess.DEVNULL)
        for i in todo:
            s, n = shots[i], names[i]; d = round(s['b'] - s['a'], 4); fr = os.path.join(TMP, n)
            bgo = os.path.join(TMP, n + '_bg.mp4'); bg_clip(bgo, s['bg'], d, i)
            while not os.path.exists(os.path.join(fr, 'DONE')):
                if node.poll() not in (None, 0): sys.exit('截帧进程出错')
                time.sleep(1)
            R.ff(['-i', bgo, '-framerate', '30', '-i', os.path.join(fr, '%05d.png'), '-filter_complex', '[0:v][1:v]overlay=0:0:eof_action=repeat,format=yuv420p[v]',
                  '-map', '[v]', '-map', '0:a', '-t', f'{d}'] + R.ENC + R.AENC + [os.path.join(SEG, n + '.mp4')])
            shutil.rmtree(fr); os.remove(bgo)
            print(f'  {i + 1}/{len(shots)} {n} {d:.2f}s', flush=True)
        node.wait()
    master = os.path.join(OUT, 'master.mp4'); R.concat([os.path.join(SEG, n + '.mp4') for n in names], master)
    grainy = os.path.join(OUT, 'master_grain.mp4')
    R.ff(['-i', master, '-vf', 'noise=alls=7:allf=t,vignette=angle=PI/6', '-an'] + R.ENC + [grainy])
    audio = os.path.join(os.environ['VL_OUT'], 'full', 'mix.wav')
    frame_png = os.path.join(OUT, 'frame_vertical.png'); build_frame(frame_png)
    R.package(grainy, audio, Fu.build_subs(), OUT, frame_png, os.environ.get('VL_NAME', '闲鱼卖闲置要交税吗_v1'), which=('v',))
    print('done', round(SB['dur'], 2))


if __name__ == '__main__':
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 4)
