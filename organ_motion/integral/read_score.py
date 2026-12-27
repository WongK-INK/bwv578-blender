"""Read staff positions from the 1891 public-domain print; crops are for proofreading."""
from pathlib import Path
from PIL import Image
import numpy as np
from scipy.signal import find_peaks
from scipy.ndimage import gaussian_filter1d
D=Path(__file__).resolve().parent/'inspect'
pages=[]
for idx in range(1,6):
    im=Image.open(D/f'p-{idx}.png')
    arr=np.asarray(im.convert('L'))<155
    ink=arr.sum(axis=1)
    yy=sorted(find_peaks(ink,distance=10,height=670)[0])
    bad={1:[1008,1031,1519,1708,2166],2:[464,813,1102,2115,2488],3:[259,273,786,800,930,1354,1906,2049,2466,2479,2615],4:[262,398,410,823,958,1384,1545,2495,2665],5:[254,264,1958,2501,2630]}
    yy=[v for v in yy if v not in bad[idx]]
    print(idx,len(yy),[int(y) for y in yy] if len(yy)!=75 else [[int(y) for y in yy[i:i+15:5]] for i in range(0,75,15)])
    if len(yy)!=75:continue
    staffmap=np.array(yy).reshape((5,3,5))
    if idx==3:staffmap[4,0]=[2479,2495,2512,2529,2547]
    if idx==5:staffmap[3,0]=[1958,1975,1992,2009,2026]
    pages.append(staffmap)
    for k in range(5):
        st=staffmap[k].ravel()
        x=382 if idx==1 and k==0 else 180
        y=st[0]-80
        im.crop((x,y,2335,st[-1]+63)).save(D/f's{idx}{k+1}.png')
if len(pages)==5:np.save(D/'staves.npy',np.stack(pages))

