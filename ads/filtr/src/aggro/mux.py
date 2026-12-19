"""Encode frames and mux one aggro ad: music -12 LUFS, no-music -14 LUFS, two-pass loudnorm + limiter."""
import json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); NAME, NUM = sys.argv[1], sys.argv[2]
D = f'{HERE}/{NAME}'; OUT = '/home/user/Wan2.2/ads/filtr/aggro'; FN = f'{NUM}_{NAME}'
os.makedirs(f'{OUT}/no_music', exist_ok=True)
m = json.load(open(f'{D}/cues.json')); dur = f"{m['frames'] / 30:.3f}"
subprocess.run(['ffmpeg', '-y', '-framerate', '30', '-i', f'{D}/frames/f%04d.jpg', '-c:v', 'libx264', '-preset', 'slow', '-crf', '20',
                '-maxrate', '8M', '-bufsize', '16M', '-pix_fmt', 'yuv420p', '-r', '30', f'{D}/v.mp4'], check=True, capture_output=True)
def measure(wav, I):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', wav, '-af', f'loudnorm=I={I}:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-'],
                       capture_output=True, text=True).stderr
    return json.loads(r[r.rindex('{'):r.rindex('}') + 1])
for wav, dst, I in ((f'{D}/a.wav', f'{OUT}/{FN}.mp4', -12), (f'{D}/s.wav', f'{OUT}/no_music/{FN}_nomusic.mp4', -14)):
    ms = measure(wav, I)
    af = (f"loudnorm=I={I}:TP=-1.5:LRA=11:measured_I={ms['input_i']}:measured_TP={ms['input_tp']}:measured_LRA={ms['input_lra']}"
          f":measured_thresh={ms['input_thresh']}:offset={ms['target_offset']}:linear=true,"
          "lowpass=f=15000,lowpass=f=15000,lowpass=f=15000,alimiter=limit=0.68:attack=2:release=80:level=disabled,afade=t=in:d=0.04,aresample=44100")
    subprocess.run(['ffmpeg', '-y', '-i', f'{D}/v.mp4', '-i', wav, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-af', af,
                    '-c:a', 'aac', '-b:a', '192k', '-t', dur, '-movflags', '+faststart', dst], check=True, capture_output=True)
    print(dst)
