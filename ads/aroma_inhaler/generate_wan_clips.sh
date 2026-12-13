#!/usr/bin/env bash
# Generate AI motion clips for the ad with Wan2.2 TI2V-5B (needs a CUDA GPU, ~24GB VRAM).
#   huggingface-cli download Wan-AI/Wan2.2-TI2V-5B --local-dir ./Wan2.2-TI2V-5B
#   bash ads/aroma_inhaler/generate_wan_clips.sh
#   python ads/aroma_inhaler/render_ad.py   # picks up ads/aroma_inhaler/wan_clips/*.mp4
set -euo pipefail
cd "$(dirname "$0")/../.."
CKPT=${CKPT:-./Wan2.2-TI2V-5B}
OUT=ads/aroma_inhaler/wan_clips
A=ads/aroma_inhaler/assets
mkdir -p "$OUT"
run() {  # name, image-or-empty, prompt
  local img=()
  [ -n "$2" ] && img=(--image "$2")
  python generate.py --task ti2v-5B --size 704*1280 --ckpt_dir "$CKPT" \
    --offload_model True --convert_model_dtype --t5_cpu --base_seed 42 \
    "${img[@]}" --prompt "$3" --save_file "$OUT/$1.mp4"
}
run s1_smoke "" "Moody cinematic close-up of thin grey cigarette smoke curling and drifting slowly upward against a dark charcoal background, soft rim light, shallow depth of field, slow motion, minimal, no people, no text."
run s2_hero "$A/hero_peppermint.png" "Premium product commercial. A mint-green gradient inhaler with a white mouthpiece stands still and upright next to fresh peppermint leaves. The camera slowly pushes in. Cool mint mist gently swirls around the product, soft studio lighting on a pale grey seamless background, crisp and refreshing mood. The product shape and label stay unchanged."
run s6_end "$A/hero_peppermint.png" "Elegant product end shot. The mint-green inhaler stands still as a few fresh peppermint leaves drift slowly down past it and a faint cool mist glows behind it. Slow camera orbit of a few degrees, soft studio light, pale grey background. The product shape and label stay unchanged."
