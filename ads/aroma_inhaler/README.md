# Herbal Aroma Inhaler: "Coming Soon" ad

A 19.6s vertical (1080x1920) launch ad: habit hook, Peppermint hero, what's inside, the three flavours, proof points, and an end card that says "Coming Soon".

- `python ads/aroma_inhaler/render_ad.py` renders `out/ad.mp4`. It runs on CPU and needs only Pillow and ffmpeg.
- `AD_BRAND="YourName" python ads/aroma_inhaler/render_ad.py` adds a brand name to the end card.
- `bash ads/aroma_inhaler/generate_wan_clips.sh` runs on a GPU. It generates Wan2.2 TI2V-5B motion clips (drifting smoke, and mint mist around the product). Re-run `render_ad.py` and it uses them in place of the still backgrounds.

Copy is in the scene functions in `render_ad.py`. Product images are in `assets/`.
