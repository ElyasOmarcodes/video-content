import subprocess as sp
f=("[0:a]apad=whole_dur=101,aformat=channel_layouts=stereo,highpass=f=70,equalizer=f=3000:t=q:w=1.2:g=1.5,acompressor=threshold=0.1:ratio=2.2:attack=8:release=160,volume=8dB,asplit=3[v][k1][k2];"
"[1:a]aresample=48000,atrim=0:101,equalizer=f=1700:t=q:w=0.8:g=-4,volume='pow(10,(if(lt(t,96.5),-5.5,-3))/20)':eval=frame:precision=float,afade=t=in:d=0.4,afade=t=out:st=98.6:d=2.4[m0];"
"[m0][k1]sidechaincompress=threshold=0.03:ratio=2.6:attack=60:release=700[m];[2:a]volume=2dB,afade=t=out:st=99.4:d=1.6[e0];[e0][k2]sidechaincompress=threshold=0.05:ratio=1.5:attack=15:release=250[e];"
"[m]asplit[m][mo];[e]asplit[e][eo];[v]asplit[v][vo];[v][m][e]amix=inputs=3:normalize=0:duration=first,alimiter=limit=0.82:level=false,atrim=0:101[o]")
sp.run(['ffmpeg','-v','error','-y','-i','vo2/vo.wav','-i','vo2/music.mp3','-i','snd/fx.wav','-filter_complex',f,'-map','[o]','-ar','48000','-c:a','pcm_s16le','mix.wav','-map','[mo]','snd/b_m.wav','-map','[eo]','snd/b_e.wav','-map','[vo]','-t','101','snd/b_v.wav'],check=True)
