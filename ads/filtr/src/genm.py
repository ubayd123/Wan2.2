import sys, time, torch
from diffusers import StableDiffusionPipeline, LCMScheduler
torch.set_num_threads(4)
pipe = StableDiffusionPipeline.from_pretrained("Meina/MeinaMix_V11", torch_dtype=torch.float32, safety_checker=None)
pipe.scheduler = LCMScheduler.from_config(pipe.scheduler.config)
pipe.load_lora_weights("latent-consistency/lcm-lora-sdv1-5"); pipe.fuse_lora()
NEG = "text, watermark, logo, signature, blurry, lowres, deformed, ugly, cigarette, smoke"
STY = ", scenery, no humans focus, anime background art, vivid saturated colors, glowing particles, sparkles, bloom, masterpiece, best quality, ultra detailed"
for line in open(sys.argv[1]):
    if not line.strip(): continue
    name, prompt = line.split('|', 1); t = time.time()
    img = pipe(prompt.strip() + STY, negative_prompt=NEG, num_inference_steps=7, guidance_scale=1.6, width=576, height=1024, generator=torch.Generator().manual_seed(abs(hash(name)) % 10**6)).images[0]
    img.save(f"{name.strip()}_m.png"); print(name, round(time.time() - t, 1), flush=True)
