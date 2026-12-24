#!/bin/bash
# 一键出片：模拟 → 配乐 → 逐帧渲染 → 合成（两遍响度归一到 -14 LUFS）
set -e; cd "$(dirname "$0")"; mkdir -p build
[ -s build/sim.js ] || python3 sim.py
[ -s build/score.wav ] || python3 score.py
[ "$1" = mux ] || node render.cjs --workers 4
M=$(ffmpeg -hide_banner -nostats -i build/score.wav -af loudnorm=I=-14:TP=-1.5:LRA=14:print_format=json -f null - 2>&1 | sed -n '/^{/,/^}/p')
g(){ echo "$M" | python3 -c "import json,sys;print(json.load(sys.stdin)['$1'])"; }
ffmpeg -v error -y -framerate 24 -i build/frames/f%05d.jpg -i build/score.wav -af "loudnorm=I=-14:TP=-1.5:LRA=14:measured_I=$(g input_i):measured_TP=$(g input_tp):measured_LRA=$(g input_lra):measured_thresh=$(g input_thresh),aresample=48000,alimiter=limit=0.84:level=false" \
  -c:v libx264 -preset medium -crf 21 -maxrate 9M -bufsize 18M -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart -shortest build/海啸_试片v1.mp4
