cd /tmp/claude-0/s/287289496576/scratchpad/hk; O=/home/user/video-content/hindukush/output; mkdir -p $O
while pgrep -f "part.py .*scene full" >/dev/null || [ "$(ls full/*.jpg | wc -l)" -lt 5699 ]; do sleep 3; pgrep -f go.sh >/dev/null || break; done
n=$(ls full/*.jpg | wc -l); echo frames $n; [ $n -eq 5699 ] || exit 1
cp /home/user/video-content/hindukush/captions.srt c.srt; cp c.srt $O/hindukush.srt
enc(){ ffmpeg -nostdin -v error -y -framerate 30 -i full/%06d.jpg -i mix.wav -map 0:v -map 1:a -vf "scale=out_range=tv,format=yuv420p$1" -c:v libx264 -crf 19 -preset fast -threads 2 -c:a aac -b:a 192k -movflags +faststart $O/$2; }
enc ",subtitles=c.srt:force_style='Fontname=Quds Black,Bold=0,Fontsize=16,Outline=0.95,Shadow=0.5,MarginV=54'" hindukush_captioned.mp4 & enc "" hindukush_clean.mp4 & wait
for f in $O/*.mp4; do ls -la $f; ffprobe -v error -show_entries stream=codec_name,width,height,nb_frames,duration -of csv=p=0 $f; ffmpeg -v error -i $f -f null - && echo decode ok; done
ffmpeg -v error -y -i $O/hindukush_captioned.mp4 -vf "fps=1/4,scale=200:-1,tile=12x4" -frames:v 1 $O/contact_sheet.jpg
