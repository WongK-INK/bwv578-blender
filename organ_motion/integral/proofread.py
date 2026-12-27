"""Register the transcribed parts directly to 1,713 noteheads in the printed score."""
from pathlib import Path
import numpy as np
from scipy import signal
from scipy.ndimage import maximum_filter1d
from music import parse
from PIL import Image,ImageDraw,ImageFont
import json, os, math
D=Path(__file__).resolve().parent/'inspect'
B=parse()
info=json.loads((D/'heads.json').read_text(encoding='utf8'))
staves=np.load(D/'staves.npy')
def staff(m,voice,u):
    if voice=='p':return 2
    if voice=='a' and (m==34 and u<12 or m==55 and u>=10 or 56<=m<=58 or m==59 and u<10):return 1
    if voice=='t' and not (m==37 and u==10 or m==38 and u in [2,10,12,14] or 39<=m<=44 or m==45 and u<8):return 1
    return 0
def clef(m,st,u):
    if st==0 or st==1 and (m==18 and u>=8 or 19<=m<=21 or m==22 and u<8 or m==61 and u>=4 or 62<=m<=64 or m==65 and u==0):return 38
    return 26
def images(si):
    st=staves[si//10-1,si%10-1]
    st=st-st[0,0]+80
    im=Image.open(D/f's{si}.png').convert('RGB')
    a=1.-np.asarray(im.convert('L')).astype('float32')/255.
    # Local templates from the score's own typeface, with contour cues and open centres.
    y,x=np.mgrid[-14:15,-15:16]
    z=(x/10.6)**2+((y+.37*x)/8.42)**2
    z2=(x/10.7)**2+((y+.5*x)/8.05)**2
    z3=(x/13.)**2+((y-.28*x)/9.15)**2
    def avg(mask):
        pat=mask.astype(np.float32)
        return signal.fftconvolve(a,pat/pat.sum(),mode='same')
    surround=avg((z>1.43)&(z<2.6)&(abs(x)<8))
    flank=avg((abs(x)>=12)&(abs(y)<7))
    mid=avg(z<.8)
    full=mid-.265*surround-.133*flank
    open_=avg((z2<1.06)&(z2>.42))-.38*avg(z2<.16)-.2*surround-.125*flank
    whole=avg((z3<1.)&(z3>.34))-.49*avg(z3<.15)-.21*surround-.10*flank
    return st,im,full,open_,whole,mid
def align(si,images_for_sys,m,left,right):
    st,im,full,half,whole,mid=images_for_sys
    marks=sorted([n for row in B[m].values() for n in row],key=lambda n:n['u'])
    us=sorted(set(n['u'] for n in marks))
    # Preserve engraving order. Small openings may be expanded to accommodate accidentals or clefs.
    step=(right-left-18)/sum((t-u)**.59 for u,t in zip(us,us[1:]+[16]))
    xs=np.arange(left+12,right-9)
    cum=np.zeros_like(xs,dtype=float)
    chain=[]
    for j,u in enumerate(us):
        pts=[n for n in marks if n['u']==u]
        scores=[]
        for n in pts:
            s=n['st']=staff(m,n['part'],u)
            yy=st[s,0]+(clef(m,s,u)-n['diatonic'])*8.64
            n['y']=round(yy)
            patch=whole if n['length']==16 else half if n['length']>=8 else full
            row=patch[n['y']-3:n['y']+4].max(0)
            scores.append(maximum_filter1d(row,9)[xs])
        cost=sum(scores)
        if j==0:
            cum=cost-(xs-left-37)**2/(95**2)
        else:
            ideal=max(24,step*(u-us[j-1])**.59)
            jumps=np.arange(19,min(int(ideal+150),len(xs)))
            prev=np.full((len(jumps),len(xs)),-1e6)
            for k,off in enumerate(jumps):
                prev[k,off:]=cum[:-off]-min(.65,.19*((off-ideal)/(.68*ideal))**2)
            idx=prev.argmax(0)
            chain.append(jumps[idx])
            cum=cost+prev[idx,np.arange(len(xs))]
    last=xs[np.argmax(cum-.1*((right-xs-step*(16-us[-1])**.59)/step)**2)]
    pos=[last]
    for c in reversed(chain):
        last=last-c[last-xs[0]]
        pos.insert(0,last)
    for n in marks:
        x0=int(pos[us.index(n['u'])]);yy=n['y']
        patch=whole if n['length']==16 else half if n['length']>=8 else full
        zone=patch[yy-4:yy+5,x0-11:x0+12]
        j,k=np.unravel_index(np.argmax(zone),zone.shape)
        n.update(x=int(x0-11+k),yc=int(yy+j-4),score=round(float(zone[j,k]),3),sys=si)
        # Search a larger vertical window at the same onset, independent of expected pitch.
        nearby=patch[yy-26:yy+27,x0-6:x0+7]
        if not nearby.size:continue
        j,k=np.unravel_index(np.argmax(nearby),nearby.shape)
        n.update(alt=int(j-26),alt_score=round(float(nearby[j,k]),3))
    return marks
def check():
    m=1;allmarks=[];trouble=[]
    for si,sys in info.items():
        si=int(si)
        dataset=images(si);im=dataset[1].copy()
        draw=ImageDraw.Draw(im)
        left=230 if si==11 else 180
        for right in sys['lines']:
            marks=align(si,dataset,m,left,right)
            for n in marks:
                x,y=n['x'],n['y']
                clr={'s':(194,0,18),'a':(15,157,16),'t':(0,123,229),'p':(142,20,231)}[n['part']]
                draw.ellipse((x-4,y-4,x+4,y+4),fill=clr,outline=(255,240,130))
                if n['score']<(.44 if n['length']>=8 else .703) or n['score']+.12<n.get('alt_score',0):
                    draw.rectangle((x-14,y-14,x+14,y+14),outline=(240,88,22),width=2)
                    trouble.append(n)
            draw.text((left,3),str(m),fill=(111,23,4))
            left=right;m+=1
            allmarks.extend(marks)
        im.save(D/f'verified_{si}.png')
    print('Inspected',len(allmarks),'symbols. Inspect',len(trouble),'by eye.')
    (D/'targets.json').write_text(json.dumps(allmarks,indent=1))
    for n in trouble:print(n['bar'],n['part'],n['u'],n['token'],n['sys'],n['x'],n['y'],n['score'],n.get('alt'),n.get('alt_score'))
    for idx in range(0,len(trouble),70):
        panel=Image.new('RGB',(7*202,math.ceil(len(trouble[idx:idx+70])/7)*124),(238,238,238))
        draw=ImageDraw.Draw(panel)
        for i,n in enumerate(trouble[idx:idx+70]):
            im=Image.open(D/f"verified_{n['sys']}.png")
            x,y=n['x'],n['y']
            cut=im.crop((x-82,y-40,x+82,y+40)).resize((196,96))
            pos=(i%7*202,i//7*124)
            panel.paste(cut,pos);draw.text((pos[0]+5,pos[1]+97),f"{idx+i} / m{n['bar']} {n['part']} {n['u']} {n['token']} {n['score']}",fill=(0,0,0))
        panel.save(D/f'unresolved{idx}.png')
if __name__=='__main__':check()
