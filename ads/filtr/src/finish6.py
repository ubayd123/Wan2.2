"""audio + encode + mux for viral batch: python3 finish6.py key [key...]"""
import sys, os, json, subprocess
import sfx3
D = os.path.dirname(os.path.abspath(__file__)); os.chdir(D)
OUT = '/home/user/Wan2.2/ads/filtr/viral'; NM = f'{OUT}/no_music'
NAMES = {'01_died': '01_vape_died', '03_breath': '03_breath_test', '04_opinion': '04_unpopular_opinion', '05_smokingarea': '05_smoking_area',
         '06_excuses': '06_excuses_rated', '07_read': '07_read_in_3_seconds', '08_hands': '08_hands_diary', '09_loop': '09_the_loop', '10_quiz': '10_quiz'}
os.makedirs(NM, exist_ok=True)
def run(cmd): subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
for key in sys.argv[1:]:
    idea, v = key.rsplit('_', 1); m = json.load(open(f'vv/{key}.json'))
    n = len([f for f in os.listdir(f'vv/{key}') if f.endswith('.jpg')]); assert n == m['frames'], (key, n, m['frames'])
    sfx3.render_audio(key)
    vid = f'vv/v_{key}.mp4'; dur = f"{m['frames'] / 30:.3f}"
    run(['ffmpeg', '-y', '-framerate', '30', '-i', f'vv/{key}/f%04d.jpg', '-c:v', 'libx264', '-preset', 'slow', '-crf', '19',
         '-pix_fmt', 'yuv420p', '-r', '30', vid])
    name = f'viral_{NAMES[idea]}_{v}'
    for wav, dst in ((f'vv/a_{key}.wav', f'{OUT}/{name}.mp4'), (f'vv/s_{key}.wav', f'{NM}/{name}_nomusic.mp4')):
        run(['ffmpeg', '-y', '-i', vid, '-i', wav, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k',
             '-t', dur, '-movflags', '+faststart', dst])
    print('done', key, name, os.path.getsize(f'{OUT}/{name}.mp4') // 1024, 'KB', flush=True)
