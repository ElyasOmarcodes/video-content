#!/bin/bash
# film halves + written layer + end background + sound. parts are encoded side by side
cd "$(dirname "$0")"; F=${1:-wind_turbine_v2.mp4}; export NODE_PATH=$(npm root -g); mkdir -p ovf; 
[ "$2" = keep ] || { for k in 0 1 2 3; do node ovl.js run $k 4 ${OA:-0} 3030 ovf & done; wait; }; echo "letters done $(ls ovf | wc -l)"
P=(0 760 1515 2272 3030); for i in ${SEG:-0 1 2 3}; do a=${P[$i]}; z=${P[$((i+1))]}; h=a; o=0; [ $a -ge 1515 ] && h=b && o=1515
 G="[0:v]trim=start_frame=$((a-o)):end_frame=$((z-o)),setpts=PTS-STARTPTS[v];"; if [ $i = 3 ]; then s=$(python3 -c "print((2818-$a)/30)"); G="$G[v]split[p][q];[q]scale=270:480,boxblur=8:2,scale=1080:1920:flags=bicubic,format=yuva420p,fade=t=in:st=$s:d=0.45:alpha=1[b];[p][b]overlay=enable='gte(t,$s)'[w];"; else G="$G[v]null[w];"; fi
 ffmpeg -nostdin -v error -y -progress p$i.txt -i kg/$h/out/film.mp4 -framerate 30 -start_number $a -i ovf/%05d.png -filter_complex "$G[1:v]trim=end_frame=$((z-a)),setpts=PTS-STARTPTS,scale=out_color_matrix=bt709:out_range=tv,format=yuva420p[c];[w][c]overlay=format=yuv420:shortest=1,format=yuv420p[o]" -map "[o]" -r 30 -c:v libx264 -crf 16 -maxrate ${MR:-24M} -bufsize 48M -preset medium -x264-params aq-mode=3:aq-strength=0.9:deblock=-1,-1 -threads 2 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -video_track_timescale 15360 seg$i.mp4 & done; wait
[ -n "$NOJOIN" ] && exit; printf "file 'seg0.mp4'\nfile 'seg1.mp4'\nfile 'seg2.mp4'\nfile 'seg3.mp4'\n" > l.txt
ffmpeg -nostdin -v error -y -f concat -safe 0 -i l.txt -i mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -t 101 -movflags +faststart $F
ffprobe -v error -count_packets -show_entries stream=codec_name,width,height,nb_read_packets,duration:format=size -of csv=p=0 $F; ffmpeg -nostdin -v error -i $F -f null - && echo decode ok
