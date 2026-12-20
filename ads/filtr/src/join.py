"""join.py CLIP WORDS_VIDEO OUT : full clip (original audio) -> crash zoom/shake + riser/crash SFX -> white flash -> words video."""
import sys, subprocess, json
clip, words, out = sys.argv[1:4]; HERE = '/tmp/claude-0/s/980674709195/scratchpad/five'
D = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', clip]).decode())
I = json.loads(subprocess.run(['ffmpeg', '-nostats', '-i', clip, '-af', 'loudnorm=print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr.split('Parsed_loudnorm')[-1].split('\n', 1)[1].rsplit('}', 1)[0] + '}')['input_i']
gain = min(8., -16 - float(I)) if float(I) > -70 else 0.          # level the clip's own audio to about -14 LUFS (max +12 dB)
TL = .4; A = D - TL
fc = (f"[0:v]fps=30,scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setsar=1,split[c0][c1];"
      f"[c0]trim=0:{A:.3f},setpts=PTS-STARTPTS[body];"
      f"[c1]trim={A:.3f}:{D:.3f},setpts=PTS-STARTPTS,scale=2160:3840,"
      f"zoompan=z='1+0.6*pow(on/12,2)':x='iw/2-iw/zoom/2+40*sin(on*2.7)*on/12':y='ih/2-ih/zoom/2+40*cos(on*3.1)*on/12':d=1:s=1080x1920:fps=30,"
      f"eq=brightness='0.0':saturation=1.4[tail];"
      f"[body][tail]concat=n=2:v=1:a=0,format=yuv420p[cv];"
      f"[1:v]fps=30,setsar=1,format=yuv420p,fade=in:st=0:d=0.22:color=white[wv];"
      f"[cv][wv]concat=n=2:v=1:a=0[v];"
      f"[0:a]aformat=sample_rates=48000:channel_layouts=stereo,volume={gain:.2f}dB,atrim=0:{D:.3f},apad=whole_dur={D:.3f},afade=t=out:st={D - .5:.3f}:d=0.5[ca];"
      f"[1:a]aformat=sample_rates=48000:channel_layouts=stereo[wa];"
      f"[ca][wa]concat=n=2:v=0:a=1[base];"
      f"[2:a]aformat=sample_rates=48000:channel_layouts=stereo,volume=0.55,adelay={int((D - 1.0) * 1000)}|{int((D - 1.0) * 1000)}[cr];"
      f"[base][cr]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.7:level=0[a]")
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', clip, '-i', words, '-i', f'{HERE}/crash.wav', '-filter_complex', fc, '-map', '[v]', '-map', '[a]',
                '-c:v', 'libx264', '-crf', '17', '-preset', 'slow', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-movflags', '+faststart', out], check=True)
print('done', out, round(D, 2), 'clip gain', round(gain, 1))
