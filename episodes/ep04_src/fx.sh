set -e
declare -A AF=( [buzz]="asetrate=24000*1.05,aresample=24000,atempo=1/1.05" \
 [sage]="aecho=0.8:0.5:50:0.15" \
 [dozy]="asetrate=24000*1.12,aresample=24000,atempo=1/1.12" \
 [puff]="asetrate=24000*1.18,aresample=24000,atempo=1/1.18,vibrato=f=6:d=0.3" \
 [ciggy]="asetrate=24000*0.92,aresample=24000,atempo=1/0.92,vibrato=f=6:d=0.2" [maya]="highpass=f=350,lowpass=f=3200,acrusher=bits=10:mix=0.25,volume=1.3" )
while IFS=$'\t' read id ch text; do
  X=""; case $id in c1|p1) X=",highpass=f=180,aecho=0.8:0.7:90:0.35,volume=0.75";; esac
  ffmpeg -nostdin -loglevel error -y -i vo/raw_$id.wav -af "${AF[$ch]}$X,silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse" -ar 44100 -ac 1 vo/$id.wav
  printf "%s\t%s\t%.2f\n" $id $ch $(ffprobe -v error -show_entries format=duration -of csv=p=0 vo/$id.wav)
done < lines.tsv
