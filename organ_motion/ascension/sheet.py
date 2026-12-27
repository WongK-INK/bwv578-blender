"""QA only. Contact sheets from our actual Blender frames."""
import sys
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
D=Path(__file__).resolve().parent
tag=sys.argv[1]
cols=int(sys.argv[2]);w=int(sys.argv[3]);h=round(w*9/16)
paths=sorted((D/'proof').glob(tag+'_*.png'))
if len(sys.argv)>4:
    ids=list(map(int,sys.argv[4].split(',')))
    paths=[p for i in ids for p in paths if int(p.stem.split('_')[-2])==i]
assert len(paths)>0
for j in range(0,len(paths),cols*6):
    part=paths[j:j+cols*6]
    p=Image.new('RGB',(w*cols,(h+3)*((len(part)+cols-1)//cols)),(18,18,18))
    pen=ImageDraw.Draw(p)
    for i,f in enumerate(part):
        x=i%cols*w;y=i//cols*(h+3)
        with Image.open(f) as src:p.paste(src.resize((w,h),Image.Resampling.LANCZOS),(x,y))
        pen.text((x+4,y+2),f.stem[len(tag)+1:],fill='white',stroke_width=1,stroke_fill='black')
    out=D/'qa'/('%s_%02d.jpg'%(tag,j//(cols*6)))
    p.save(out,quality=94,subsampling=0)
    print(out)
