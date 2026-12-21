"""split.py NAME NN CLIP : top third = words, bottom two thirds = clip (cut when the text finishes), then full-screen end card."""
import sys, json, subprocess
name, nn, clip = sys.argv[1:4]
FOUR = '/tmp/claude-0/s/980674709195/scratchpad/four'; O = '/home/user/Wan2.2/ads/filtr/aggro'
c = json.load(open(f'{FOUR}/{name}/cues.json')); TE = c['end']; DUR = c['frames'] / 30
for src, dst in ((f'{O}/{nn}_{name}.mp4', f'{O}/{nn}_{name}_split.mp4'), (f'{O}/no_music/{nn}_{name}_nomusic.mp4', f'{O}/no_music/{nn}_{name}_split_nomusic.mp4')):
    fc = (f"[0:v]fps=30,split[w1][w2];"
          f"[w1]trim=0:{TE:.3f},setpts=PTS-STARTPTS,crop=1080:640:0:0[top];"
          f"[1:v]fps=30,scale=1080:1280:force_original_aspect_ratio=increase,crop=1080:1280,setsar=1,trim=0:{TE:.3f},setpts=PTS-STARTPTS[bot];"
          f"[top][bot]vstack,format=yuv420p,setsar=1[sv];"
          f"[w2]trim={TE:.3f}:{DUR:.3f},setpts=PTS-STARTPTS,format=yuv420p,setsar=1[ev];"
          f"[sv][ev]concat=n=2:v=1:a=0[v];"
          f"[1:a]aformat=sample_rates=48000:channel_layouts=stereo,atrim=0:{TE:.3f},asetpts=N/SR/TB,loudnorm=I=-28:TP=-8,afade=t=out:st={TE - .08:.3f}:d=0.08,apad[ca];"
          f"[0:a]aformat=sample_rates=48000:channel_layouts=stereo[wa];"
          f"[wa][ca]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.8:level=0[a]")
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-stream_loop', '-1', '-i', clip, '-filter_complex', fc, '-map', '[v]', '-map', '[a]', '-t', f'{DUR:.3f}',
                    '-c:v', 'libx264', '-crf', '17', '-preset', 'slow', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-movflags', '+faststart', dst], check=True)
    print('done', dst)
