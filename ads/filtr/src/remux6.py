"""re-mux every viral video with two-pass loudness normalisation (music -12 LUFS, sfx-only -14 LUFS)"""
import sys, os, json, subprocess, re
from concurrent.futures import ThreadPoolExecutor
OUT = '/home/user/Wan2.2/ads/filtr/viral'; NM = f'{OUT}/no_music'
NAMES = {'01_died': '01_vape_died', '03_breath': '03_breath_test', '04_opinion': '04_unpopular_opinion', '05_smokingarea': '05_smoking_area',
         '06_excuses': '06_excuses_rated', '07_read': '07_read_in_3_seconds', '08_hands': '08_hands_diary', '09_loop': '09_the_loop', '10_quiz': '10_quiz'}
D = os.path.dirname(os.path.abspath(__file__)); os.chdir(D)
def measure(wav, I):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', wav, '-af', f'loudnorm=I={I}:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-'],
                       capture_output=True, text=True).stderr
    return json.loads(r[r.rindex('{'):r.rindex('}') + 1])
def mux(key):
    idea, v = key.rsplit('_', 1); m = json.load(open(f'vv/{key}.json')); dur = f"{m['frames'] / 30:.3f}"
    name = f'viral_{NAMES[idea]}_{v}'; out = []
    for wav, dst, I in ((f'vv/a_{key}.wav', f'{OUT}/{name}.mp4', -12), (f'vv/s_{key}.wav', f'{NM}/{name}_nomusic.mp4', -14)):
        ms = measure(wav, I)
        af = (f"loudnorm=I={I}:TP=-1.5:LRA=11:measured_I={ms['input_i']}:measured_TP={ms['input_tp']}:measured_LRA={ms['input_lra']}"
              f":measured_thresh={ms['input_thresh']}:offset={ms['target_offset']}:linear=true,aresample=44100")
        subprocess.run(['ffmpeg', '-y', '-i', f'vv/v_{key}.mp4', '-i', wav, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-af', af,
                        '-c:a', 'aac', '-b:a', '192k', '-t', dur, '-movflags', '+faststart', dst], check=True, capture_output=True)
        out.append(f"{ms['input_i']}->{I}")
    return key, out
keys = sys.argv[1:]
with ThreadPoolExecutor(4) as ex:
    for k, o in ex.map(mux, keys): print(k, *o, flush=True)
