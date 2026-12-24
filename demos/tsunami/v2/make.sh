#!/bin/bash
# 质感样片一键出片：配乐 → 逐帧出图 → 合成（-14 LUFS）。先在上一级跑过 sim.py
set -e; cd "$(dirname "$0")"; B=../build
[ -s $B/sim.js ] || python3 ../sim.py
[ -s $B/score_v2.wav ] || python3 score.py
[ "$1" = mux ] || node render.cjs --w 810 --n 3 --to 21.6 --workers 4
M=$(ffmpeg -hide_banner -nostats -i $B/score_v2.wav -af loudnorm=I=-14:TP=-1.5:LRA=14:print_format=json -f null - 2>&1 | sed -n '/^{/,/^}/p')
g(){ echo "$M" | python3 -c "import json,sys;print(json.load(sys.stdin)['$1'])"; }
ffmpeg -v error -y -framerate 24 -i $B/v2/f%05d.jpg -i $B/score_v2.wav -af "loudnorm=I=-14:TP=-1.5:LRA=14:measured_I=$(g input_i):measured_TP=$(g input_tp):measured_LRA=$(g input_lra):measured_thresh=$(g input_thresh),aresample=48000,alimiter=limit=0.84:level=false" \
  -c:v libx264 -preset medium -crf 19 -maxrate 14M -bufsize 28M -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart -shortest $B/海啸_质感样片v2.mp4
