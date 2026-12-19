"""Mux the motivational edit with two-pass loudness normalisation and clean true peaks (music -12 LUFS, no-music -14 LUFS)."""
import json, os, subprocess
D = os.path.dirname(os.path.abspath(__file__)); os.chdir(D)
OUT = '/home/user/Wan2.2/ads/filtr/motivation'; NAME = 'motivation_01_never_about_the_smoke'
def measure(wav, I):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', wav, '-af', f'loudnorm=I={I}:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-'],
                       capture_output=True, text=True).stderr
    return json.loads(r[r.rindex('{'):r.rindex('}') + 1])
m = json.load(open('motiv.json')); dur = f"{m['frames'] / 30:.3f}"
for wav, dst, I in (('a_motiv.wav', f'{OUT}/{NAME}.mp4', -12), ('s_motiv.wav', f'{OUT}/no_music/{NAME}_nomusic.mp4', -14)):
    ms = measure(wav, I)
    af = (f"loudnorm=I={I}:TP=-1.5:LRA=11:measured_I={ms['input_i']}:measured_TP={ms['input_tp']}:measured_LRA={ms['input_lra']}"
          f":measured_thresh={ms['input_thresh']}:offset={ms['target_offset']}:linear=true,"
          "lowpass=f=15000,lowpass=f=15000,lowpass=f=15000,alimiter=limit=0.68:attack=2:release=80:level=disabled,afade=t=in:d=0.04,aresample=44100")
    subprocess.run(['ffmpeg', '-y', '-i', 'v_motiv.mp4', '-i', wav, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-af', af,
                    '-c:a', 'aac', '-b:a', '192k', '-t', dur, '-movflags', '+faststart', dst], check=True, capture_output=True)
    print(dst, ms['input_i'], '->', I)
