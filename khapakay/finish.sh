#!/bin/bash
# Last job: waits for the sealed letters and sound, then for all frames, joins them and squeezes the film with HandBrake. Everything private stays sealed.
set -u; cd "$(dirname "$0")"; read A B N < go.txt; JOBS=${JOBS:-19}; API="repos/$GITHUB_REPOSITORY"; T0=$(date +%s); el(){ echo $(( $(date +%s)-T0 )); }
echo "waiting for the sealed bundle"
while :; do git fetch -q --depth 1 origin "$GITHUB_REF_NAME" 2>/dev/null && git cat-file -e FETCH_HEAD:khapakay/seal/$GITHUB_RUN_ID.key 2>/dev/null && break; [ $(el) -gt 5400 ] && { echo 'no bundle'; exit 1; }; sleep 15; done
git cat-file blob FETCH_HEAD:khapakay/seal/$GITHUB_RUN_ID.key > s.key; git cat-file blob FETCH_HEAD:khapakay/seal/$GITHUB_RUN_ID.bin > s.bin; ls -la s.key s.bin
openssl pkeyutl -decrypt -inkey "$RUNNER_TEMP/run.pem" -in s.key -out s.k && openssl enc -d -aes-256-ctr -pbkdf2 -pass file:s.k -in s.bin | tar x -C w || { echo 'bundle does not open'; exit 1; }
echo "bundle open after $(el) s"; (python3 -m http.server 8131 --bind 127.0.0.1 --directory w >/dev/null 2>&1 &); sleep 1
mkdir -p ov; for k in 0 1 2 3; do node w/ovl.js run $k 4 $A $B ov & done; wait $(jobs -p | tail -4); echo "letters $(ls ov | wc -l)"
mkdir -p frames got; have(){ ls got | wc -l; }
while [ $(have) -lt $JOBS ] && [ $(el) -lt 18300 ]; do
  gh api "$API/actions/runs/$GITHUB_RUN_ID/artifacts?per_page=100" --jq '.artifacts[]|select(.name|startswith("f"))|[.id,.name]|@tsv' > list 2>/dev/null
  while read -r i n; do [ -e got/$n ] && continue; rm -rf t; mkdir t; gh api "$API/actions/artifacts/$i/zip" > t/z.zip && unzip -qo t/z.zip -d t && openssl pkeyutl -decrypt -inkey "$RUNNER_TEMP/run.pem" -in t/part.key2 -out t/k && openssl enc -d -aes-256-ctr -pbkdf2 -pass file:t/k -in t/part.bin | tar x -C frames && touch got/$n && echo "$n in, $(el) s"; done < list
  rm -rf t; [ $(have) -lt $JOBS ] && sleep 60; done
M=0; for((i=A;i<B;i++)); do [ -s frames/$(printf %05d $i).jpg ] || M=$((M+1)); done; echo "missing $M"
if [ $M -gt 0 ]; then for k in 0 1 2; do OUT=frames timeout $((20100-$(el))) node cpu.js $k 3 $A $B $N & done; wait $(jobs -p | tail -3); fi
for((i=A;i<B;i++)); do f=frames/$(printf %05d $i).jpg; [ -s $f ] || { echo "still missing $i"; cp "$(ls frames/*.jpg | awk -v f=$f '$0<f' | tail -1)" $f; }; done
ffmpeg -v error -y -framerate 30 -start_number $A -i frames/%05d.jpg -framerate 30 -start_number $A -i ov/%05d.png -ss $(python3 -c "print($A/30)") -i w/mix.flac -filter_complex "[0]scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv444p[a];[1]scale=out_color_matrix=bt709:out_range=tv,format=yuva444p[o];[a][o]overlay=format=yuv444,format=yuv420p[v]" -map '[v]' -map 2:a -c:v libx264 -preset medium -crf 10 -color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv -c:a flac -t $(python3 -c "print(($B-$A)/30)") master.mkv || exit 1
mkdir -p out; HandBrakeCLI -i master.mkv -o out/khapakay.mp4 -f av_mp4 -O -e x264 -q 20 --encoder-preset slow --encoder-profile high -r 30 --cfr -E av_aac -B 192 --crop 0:0:0:0 --non-anamorphic -w 1080 -l 1920 2>&1 | tail -3
ls -la master.mkv out; ffprobe -v error -show_entries stream=codec_name,width,height,nb_frames,duration -of csv out/khapakay.mp4
ffmpeg -v error -y -i master.mkv -c:v libx264 -preset slow -crf 16 -c:a aac -b:a 256k -movflags +faststart out/khapakay_hq.mp4
mkdir -p sealed; openssl rand -hex 32 > k; tar cf - -C out . | openssl enc -aes-256-ctr -pbkdf2 -pass file:k > sealed/film.bin; openssl pkeyutl -encrypt -pubin -inkey <(openssl x509 -in pub.pem -pubkey -noout) -in k -out sealed/film.key; echo "done after $(el) s"
