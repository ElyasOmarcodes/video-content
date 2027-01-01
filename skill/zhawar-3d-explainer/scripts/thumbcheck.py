# How will the cover really be seen?  python3 thumbcheck.py cover.jpg [sheet.png]
import sys;from PIL import Image,ImageDraw,ImageFilter
f=sys.argv[1];o=sys.argv[2] if len(sys.argv)>2 else f.rsplit('.',1)[0]+'_check.png'
im=Image.open(f).convert('RGB')
if abs(im.width/im.height-9/16)>.01:print('WRONG SHAPE: must be 9:16, is',im.size)
if im.width<1080:print('TOO SMALL: at least 1080 wide')
im=im.resize((1080,1920));S=Image.new('RGB',(1500,760),(18,18,18));d=ImageDraw.Draw(S)
grid=im.crop((0,240,1080,1680))
S.paste(grid.resize((120,160),Image.LANCZOS),(20,40));S.paste(grid.resize((240,320),Image.LANCZOS),(20,230))   # profile at real size and twice
S.paste(grid.convert('L').convert('RGB').resize((240,320),Image.LANCZOS),(280,230));S.paste(grid.filter(ImageFilter.GaussianBlur(45)).resize((240,320)),(540,230))
u=im.copy();p=ImageDraw.Draw(u,'RGBA');p.rectangle((0,0,1080,240),fill=(255,0,0,70));p.rectangle((0,1680,1080,1920),fill=(255,0,0,70));p.rectangle((930,760,1080,1680),fill=(255,180,0,90));p.rectangle((0,1440,930,1680),fill=(255,180,0,90))
S.paste(u.resize((396,704),Image.LANCZOS),(1080,30))
for x,y,t in((20,15,'profile, real size'),(20,570,'x2'),(280,570,'grey: still readable?'),(540,570,'blurred: where does the eye go?'),(1080,740,'red: cut off in profile. orange: TikTok buttons and caption')):d.text((x,y),t,fill=(230,230,230))
S.save(o);print('look at',o)
