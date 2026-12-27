"""Check decoded audio onset, scene cuts and continuity against local render. No playback."""
from pathlib import Path
from sys import argv
import numpy as np
from scipy import signal
import av,wave
from PIL import Image
D=Path(__file__).resolve().parent
path=Path(argv[1])
with wave.open(str(D/'BWV578.wav')) as inp:
    source=np.frombuffer(inp.readframes(inp.getnframes()),'<i2').reshape((-1,2)).astype(float)/32768.
with av.open(str(path)) as file:
    audio=np.concatenate([fr.to_ndarray().reshape(2,-1).T for fr in file.decode(audio=0)],axis=0)[:len(source)]
assert source.shape==audio.shape==(480000,2)
L=source.mean(axis=1)
R=audio.mean(axis=1)
corr=signal.correlate(R,L,'full',method='fft')
offset=np.argmax(corr)-len(L)+1
similarity=np.corrcoef(L,R)[0,1]
print('Audio alignment offset in samples',offset,'correlation',round(similarity,5))
assert abs(offset)<=2 and similarity>.98
changes=[]
prev=None
cuts=(40,112,166,238)
special=(1,18,39,40,64,111,112,148,165,166,202,236,237,238,270,300)
with av.open(str(path)) as file:
    for f,fr in enumerate(file.decode(video=0),1):
        y=fr.reformat(width=240,height=134,format='gray').to_ndarray().astype('float32')
        assert 4<y.mean()<240 and y.std()>4,(f,y.mean(),y.std())
        if prev is not None:
            change=np.abs(y-prev).mean()
            changes.append((float(change),f))
        prev=y
        if f in special:
            rgb=fr.to_ndarray(format='rgb24')
            with Image.open(D/'vigil_frames'/('B_%04d.png'%f)) as im:
                ref=np.asarray(im.convert('RGB'))
                mae=np.abs(rgb.astype('int16')-ref).mean()
                assert mae<6,(f,mae)
            print('frame',f,'mean',round(y.mean(),1),'MAE',round(mae,2))
assert f==300
detected=sorted(n for change,n in sorted(changes,reverse=True)[:4])
print('Observed cuts',detected,'slowest frame difference',min(changes))
assert detected==list(cuts)
for a,b in zip((1,*cuts),(*cuts,301)):
    vals=[q for q,k in changes if a<k<b]
    print('Shot',a,b-1,'peak/mean motion diff',round(max(vals),3),round(np.mean(vals),3))
assert min(changes)[0]>.001
print('PASS: Sound, image fidelity, scene order and continuous movement')
