#!/bin/bash
set -e
cd /tmp/claude-0/s/980674709195/scratchpad/ad2
while pgrep -f "blend/anim.py" >/dev/null; do sleep 60; done
rm -rf comp; python3 compose.py comp
ffmpeg -y -loglevel error -framerate 24 -i comp/c%05d.jpg -i soundtrack.wav -c:v libx264 -preset slow -crf 19 -pix_fmt yuv420p -c:a aac -b:a 192k -shortest -movflags +faststart /home/user/Wan2.2/ads/ad02_almost_2027.mp4
ffprobe -v error -show_entries format=duration -of csv=p=0 /home/user/Wan2.2/ads/ad02_almost_2027.mp4
