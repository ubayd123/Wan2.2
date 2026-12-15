# Episode 2: The 3 PM Craving Emergency (source)

1. Voices: `pip install kokoro-onnx soundfile`, then put `kokoro-v1.0.onnx` and `voices-v1.0.bin` (from github.com/thewh1teagle/kokoro-onnx releases, model-files-v1.0) in `../kok/`. Run `mkdir -p vo && python3 tts.py && bash fx.sh`.
2. `python3 audio.py` builds `soundtrack.wav` and `timeline.js`.
3. `mkdir frames && for i in 0 1 2 3; do node render.js $i 4 & done; wait`
4. `ffmpeg -framerate 30 -i frames/f%05d.jpg -i soundtrack.wav -c:v libx264 -crf 19 -pix_fmt yuv420p -c:a aac -shortest ../ep02_3pm_craving_emergency.mp4`

`charlib.js` holds the shared character drawings (Buzz, Sage, Dozy, Ciggy, Puff).
