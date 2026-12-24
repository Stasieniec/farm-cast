# Measures how every point moves between neighbouring frames, so the page can draw the moments in
# between (src/scripts/scrub.ts). Needs opencv-python-headless.
# usage: flow.py <png dir> <bed|potato> <background hex>
# Writes src/assets/flow/<name>-1.webp (every frame) and -2.webp (every other frame, for phones).
# One tile per pair, 8 per row: left half forward motion, right half backward. Red is x, green is y,
# 0.5 is still, and the full range is +-RANGE[stride] pixels of the rendered frame.
import sys,glob,os,cv2,numpy as np
from PIL import Image
src,name,bg=sys.argv[1:4];bg=np.array([int(bg.lstrip('#')[i:i+2],16) for i in(4,2,0)],np.float32)
CELL=16;COLS=8;RANGE={1:16,2:32}
out=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../src/assets/flow');os.makedirs(out,exist_ok=True)
def gray(p):
    a=cv2.imread(p,-1).astype(np.float32);al=a[...,3:]/255
    return cv2.cvtColor((a[...,:3]*al+bg*(1-al)).astype(np.uint8),cv2.COLOR_BGR2GRAY)
dis=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
def flow(a,b):
    f=dis.calc(a,b,None);h,w=a.shape
    return cv2.resize(cv2.GaussianBlur(f,(0,0),CELL/2),(w//CELL,h//CELL),interpolation=cv2.INTER_AREA)
fr=[gray(p) for p in sorted(glob.glob(src+'/*.png'))];h,w=fr[0].shape;tw,th=w//CELL,h//CELL
for st in(1,2):
    seq=fr if st==1 else [f for i,f in enumerate(fr) if i%2==0 or i==len(fr)-1]
    n=len(seq)-1;rows=-(-n//COLS);at=np.full((rows*th,COLS*2*tw,3),128,np.uint8);worst=0
    for i in range(n):
        for k,(a,b) in enumerate(((seq[i],seq[i+1]),(seq[i+1],seq[i]))):
            f=flow(a,b);worst=max(worst,float(np.abs(f).max()));y=i//COLS*th;x=(i%COLS*2+k)*tw
            at[y:y+th,x:x+tw,:2]=np.clip(np.round((f/(2*RANGE[st])+.5)*255),0,255)
    p=f'{out}/{name}-{st}.webp';Image.fromarray(at).save(p,lossless=True,method=6);print(p,at.shape,os.path.getsize(p)//1024,'KB, largest move',round(worst,1))
