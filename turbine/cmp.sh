#!/bin/bash
# the same 4 seconds in four versions: old / new picture, with / without strong compression
cd "$(dirname "$0")"; mkdir -p qt/out; V="-c:v libx264 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -an -movflags +faststart"
ffmpeg -nostdin -v error -y -t 4 -i kg/a/out/film.mp4 $V -crf 19 -maxrate 14M -bufsize 28M -preset medium qt/out/1_old_compressed.mp4 &
ffmpeg -nostdin -v error -y -t 4 -i kg/a/out/film.mp4 $V -crf 8 -preset medium qt/out/2_old_light.mp4 &
ffmpeg -nostdin -v error -y -t 4 -i kg/t/out/film.mp4 $V -crf 19 -maxrate 14M -bufsize 28M -preset medium qt/out/3_new_compressed.mp4 & wait
ffmpeg -nostdin -v error -y -t 4 -i kg/t/out/film.mp4 $V -crf 8 -preset medium qt/out/4_new_light.mp4 &
ffmpeg -nostdin -v error -y -t 4 -i kg/t/out/film.mp4 $V -crf 16 -maxrate 40M -bufsize 80M -preset slow -x264-params aq-mode=3:aq-strength=0.9:deblock=-1,-1 qt/out/5_new_best.mp4 & wait
ls -la qt/out
