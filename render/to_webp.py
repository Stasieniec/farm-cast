# Converts rendered PNGs to the site's WebP frames, slightly brightened.
# usage: to_webp.py <png dir> <bed|crates|potato> [brightness] [background hex] [quality]
import sys,glob,os
from PIL import Image,ImageEnhance
src,name=sys.argv[1:3];b=float(sys.argv[3]) if len(sys.argv)>3 else 1
bg=sys.argv[4] if len(sys.argv)>4 else None
out=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../src/assets/frames',name);os.makedirs(out,exist_ok=True)
for f in glob.glob(out+'/*.webp'):os.remove(f)
for f in sorted(glob.glob(src+'/*.png')):
    im=Image.open(f).convert('RGBA');a=im.getchannel('A');im=ImageEnhance.Brightness(im.convert('RGB')).enhance(b);im.putalpha(a)
    if bg:
        o=Image.new('RGB',im.size,bg);o.paste(im,(0,0),im);o.save(os.path.join(out,os.path.basename(f)[:-4]+'.webp'),quality=int(sys.argv[5]) if len(sys.argv)>5 else 70,method=6);continue
    im.save(os.path.join(out,os.path.basename(f)[:-4]+'.webp'),quality=66,alpha_quality=92,method=6)
