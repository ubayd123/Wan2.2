cd /tmp/claude-0/s/980674709195/scratchpad/breath || exit 1; rm -f seg?.mp4 segs.txt
for i in 0 1 2 3 4 5 6 7; do echo "file 'seg$i.mp4'" >> segs.txt; done
for r in "0 1 2 3" "4 5 6 7"; do for i in $r; do OMP_NUM_THREADS=1 python3 hcomp.py out seg$i.mp4 seg $i 8 & done; wait; done
ffmpeg -v error -y -f concat -safe 0 -i segs.txt -c copy breath_v.mp4
I=$(ffmpeg -hide_banner -nostats -i breath.wav -af ebur128 -f null - 2>&1 | grep "I:" | tail -1 | awk '{print $2}'); G=$(python3 -c "print(round(-13.7 - ($I), 2))"); echo "source $I LUFS, gain $G dB"
ffmpeg -v error -y -i breath_v.mp4 -i breath.wav -c:v copy -af "volume=${G}dB,aresample=192000,alimiter=limit=0.80:level=0:attack=1:release=50" -ar 48000 -c:a aac -b:a 256k -shortest -movflags +faststart breath_energy.mp4
