set -e
M=../voices/en_US-libritts_r-medium.onnx
declare -A SPK=( [buzz]=520 [ciggy]=800 [puff]=840 [sage]=360 [dozy]=280 [narr]=600 )
declare -A LEN=( [buzz]=0.72 [ciggy]=1.15 [puff]=0.95 [sage]=1.6 [dozy]=1.25 [narr]=1.05 )
declare -A AF=( [buzz]="asetrate=22050*1.12,aresample=22050,atempo=1/1.12" \
 [ciggy]="asetrate=22050*0.9,aresample=22050,atempo=1/0.9,vibrato=f=7:d=0.25" \
 [puff]="asetrate=22050*1.18,aresample=22050,atempo=1/1.18,vibrato=f=5:d=0.35" \
 [sage]="asetrate=22050*0.95,aresample=22050,atempo=1/0.95,aecho=0.8:0.6:60:0.2" \
 [dozy]="asetrate=22050*1.3,aresample=22050,atempo=1/1.3" [narr]="anull" )
while IFS=$'\t' read id ch text; do
  echo "$text" | python3 -m piper -m $M -s ${SPK[$ch]} --length-scale ${LEN[$ch]} --sentence-silence $([ $ch = sage ] && echo 0.45 || echo 0.15) -f vo/raw_$id.wav 2>/dev/null
  ffmpeg -nostdin -loglevel error -y -i vo/raw_$id.wav -af "${AF[$ch]},silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse" -ar 44100 -ac 1 vo/$id.wav
  printf "%s\t%s\t%.2f\n" $id $ch $(ffprobe -v error -show_entries format=duration -of csv=p=0 vo/$id.wav)
done < ${LINES:-lines.tsv}
