"""voice + music + effects -> mix.wav (200 s). Voice is only level-matched; music and effects duck under it."""
import subprocess as sp,sys
R='/home/user/video-content/hindukush'
f=("[0:a]aresample=48000,adelay=4500:all=1,apad=whole_dur=199.9667,aformat=channel_layouts=stereo,volume=1.5dB,asplit=3[v][k1][k2];"
"[1:a]aresample=48000,atempo=0.972,atrim=0:199.9667,equalizer=f=1700:t=q:w=0.8:g=-4,volume='if(lt(t,4.3),-5.5,if(lt(t,5.2),-5.5-3.5*(t-4.3)/0.9,if(lt(t,194.3),-9,if(lt(t,195.3),-9+4*(t-194.3),-5))))':eval=frame:precision=float,afade=t=in:d=0.6,afade=t=out:st=197.2:d=2.7[m0];")
f=f.replace("volume='if(lt(t,4.3),-5.5,if(lt(t,5.2),-5.5-3.5*(t-4.3)/0.9,if(lt(t,194.3),-9,if(lt(t,195.3),-9+4*(t-194.3),-5))))'","volume='pow(10,(if(lt(t,4.3),-5.5,if(lt(t,5.2),-5.5-3.5*(t-4.3)/0.9,if(lt(t,194.3),-9,if(lt(t,195.3),-9+4*(t-194.3),-5)))))/20)'")
f+=("[m0][k1]sidechaincompress=threshold=0.03:ratio=2.6:attack=60:release=700[m];"
"[2:a]volume=3dB[e0];[e0][k2]sidechaincompress=threshold=0.05:ratio=1.5:attack=15:release=250[e];"
"[m]asplit[m][mo];[e]asplit[e][eo];[v]asplit[v][vo];[v][m][e]amix=inputs=3:normalize=0:duration=first,alimiter=limit=0.84:level=false,atrim=0:199.9667[o]")
sp.run(['ffmpeg','-v','error','-y','-i',R+'/voice.mp3','-i','snd/music.mp3','-i','snd/fx.wav','-filter_complex',f,'-map','[o]','-c:a','pcm_s16le','mix.wav','-map','[mo]','snd/b_music.wav','-map','[eo]','snd/b_fx.wav','-map','[vo]','-t','199.9667','snd/b_voice.wav'],check=True)
