# Episode 1 — Smoke Break Hijack (source)

Rebuild steps (run inside this folder):
1. Voices: download Piper voice `en_US-libritts_r-medium` into `../voices/`, then `bash vo.sh` (writes `vo/*.wav`; `vo.sh` also expects `vo/yawn.wav`, see below).
   Yawn: `echo "Haaaaaaaah... mmm." | python3 -m piper -m ../voices/en_US-libritts_r-medium.onnx -s 280 --length-scale 2.2 -f vo/raw_yawn.wav`, then pitch it up 1.25x into `vo/yawn.wav`.
2. `python3 audio.py` → `soundtrack.wav` + `timeline.js` (line timings and lip-sync envelopes).
3. `mkdir frames && for i in 0 1 2 3; do node render.js $i 4 & done; wait` (Playwright, 30 fps).
4. `ffmpeg -framerate 30 -i frames/f%05d.jpg -i soundtrack.wav -c:v libx264 -crf 19 -pix_fmt yuv420p -c:a aac -shortest ../ep01_smoke_break_hijack.mp4`

`node snap.js 1.5 9.5 ...` renders single test frames at given times.
