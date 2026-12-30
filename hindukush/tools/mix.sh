#!/bin/bash
# mix.sh voice music out.wav : voice untouched except level; music ducks under it
ffmpeg -v error -y -i "$1" -i "$2" -filter_complex "[0:a]aresample=48000,volume=2dB,apad=whole_dur=189.967,asplit[v][k];[1:a]aresample=48000,atrim=0:189.967,volume=-10dB,equalizer=f=1800:t=q:w=0.8:g=-5,afade=t=in:d=1.2,afade=t=out:st=186.4:d=3.5[m];[m][k]sidechaincompress=threshold=0.03:ratio=2.2:attack=60:release=700[d];[v][d]amix=inputs=2:normalize=0:duration=first,alimiter=limit=0.84:level=false[o]" -map "[o]" -c:a pcm_s16le "$3"
