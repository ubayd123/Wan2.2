cd /tmp/claude-0/s/980674709195/scratchpad/dom || exit 1; rm -f seg*.mp4 segs.txt
for i in 0 1 2 3 4 5 6 7; do echo "file 'seg$i.mp4'" >> segs.txt; done
for r in "0 1 2 3" "4 5 6 7"; do for i in $r; do OMP_NUM_THREADS=1 python3 comp.py out seg$i.mp4 seg $i 8 & done; wait; done
ffmpeg -v error -y -f concat -safe 0 -i segs.txt -c copy dom_v.mp4
I=$(ffmpeg -hide_banner -nostats -i dom.wav -af ebur128 -f null - 2>&1 | grep "I:" | tail -1 | awk '{print $2}'); G=$(python3 -c "print(round(-13.7 - ($I), 2))"); echo "source $I LUFS, gain $G dB"
ffmpeg -v error -y -i dom_v.mp4 -i dom.wav -c:v copy -af "volume=${G}dB,alimiter=limit=0.68:level=0:attack=2:release=60" -ar 48000 -c:a aac -b:a 256k -shortest -movflags +faststart dominoes_energy.mp4
ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,nb_frames,pix_fmt,sample_rate,channels:format=duration,size -of default=nw=1 dominoes_energy.mp4 | tr '\n' ' '
