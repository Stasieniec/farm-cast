# Converts rendered PNGs to the site's WebP frames, slightly brightened.
# usage: to_webp.py <png dir> <bed|crates|potato> [brightness]
import sys,glob,os
from PIL import Image,ImageEnhance
src,name=sys.argv[1:3];b=float(sys.argv[3]) if len(sys.argv)>3 else 1
out=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../src/assets/frames',name);os.makedirs(out,exist_ok=True)
for f in glob.glob(out+'/*.webp'):os.remove(f)
for f in sorted(glob.glob(src+'/*.png')):
    im=Image.open(f).convert('RGBA');a=im.getchannel('A');im=ImageEnhance.Brightness(im.convert('RGB')).enhance(b);im.putalpha(a)
    im.save(os.path.join(out,os.path.basename(f)[:-4]+'.webp'),quality=66,alpha_quality=92,method=6)
