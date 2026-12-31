#!/bin/bash
# joins the two halves, burns captions, adds the sound
cd "$(dirname "$0")"; F=wind_turbine_v1.mp4
printf "file 'kg/a/out/film.mp4'\nfile 'kg/b/out/film.mp4'\n" > l.txt
for h in a b; do o=0; [ $h = b ] && o=33; ffmpeg -nostdin -v error -y -i kg/$h/out/film.mp4 -vf "setpts=PTS+$o/TB,subtitles=cap.ass,setpts=PTS-STARTPTS" -r 30 -c:v libx264 -crf 19 -maxrate 14M -bufsize 28M -preset medium -threads 2 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -video_track_timescale 15360 seg_$h.mp4 & done; wait
printf "file 'seg_a.mp4'\nfile 'seg_b.mp4'\n" > l.txt
ffmpeg -nostdin -v error -y -f concat -safe 0 -i l.txt -i mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -t 66 -movflags +faststart $F
ffprobe -v error -show_entries stream=codec_name,width,height,nb_frames,duration:format=size -of csv=p=0 $F; ffmpeg -nostdin -v error -i $F -f null - && echo decode ok
