"""Decode GrandOrgue demo V1 pipe samples, preserving the original RIFF metadata."""
import io, json, struct, zipfile, wave, hashlib
from pathlib import Path
import av
import numpy as np

home = Path(__file__).resolve().parent
archive = next(home.glob('grandorgue-*.windows.x86_64.zip'), None)
digest = 'd9332eb3435f71ad3dc8e4c4ab1b999f63886771f08e4097bfb330f1cd6814de'
if archive:
    assert hashlib.sha256(archive.read_bytes()).hexdigest() == digest
demo = next(home.rglob('demo-*.orgue'))
out = home / 'pipes'
out.mkdir(exist_ok=True)
maps = {}
with zipfile.ZipFile(demo) as z:
    (out/'demo.organ.txt').write_bytes(z.read('demo.organ'))
    for name in z.namelist():
        if not name.endswith('.wav') or name.startswith('Sounds/'):
            continue
        data = z.read(name)
        assert data[:4] == b'wvpk'
        riff = data.index(b'RIFF')
        pos = riff+12
        while data[pos:pos+4] != b'data':
            assert pos < 1024
            pos += 8 + struct.unpack_from('<I',data,pos+4)[0]
        expected = struct.unpack_from('<I',data,pos+4)[0]
        header = data[riff:pos+8]
        with av.open(io.BytesIO(data), format='wv') as inp:
            frames=[]
            for f in inp.decode(audio=0):
                assert f.format.name == 's16p' and f.sample_rate==44100
                frames.append(f.to_ndarray().T)
            pcm=np.concatenate(frames).astype('<i2').tobytes()
        assert len(pcm)==expected
        p=out/name
        assert p.resolve().is_relative_to(out.resolve())
        p.parent.mkdir(exist_ok=True)
        p.write_bytes(header+pcm)
        with wave.open(str(p),'rb') as w:
            assert w.getnframes()*w.getsampwidth()*w.getnchannels()==expected
        smpl=struct.unpack_from('<15I',header,header.index(b'smpl')+8)
        cue=struct.unpack_from('<I',header,header.index(b'cue ')+32)[0]
        start,end=smpl[11],smpl[12]+1
        assert 0<=start<end<=cue<=len(pcm)//4,(name,start,end,cue,len(pcm)//4)
        maps[name] = dict(root=smpl[3]+smpl[4]/2**32,begin=start,end=end,release=cue,
                          frames=len(pcm)//4)
(out/'pipes.json').write_text(json.dumps(maps,indent=2),encoding='utf-8')
print('Verified',len(maps),'stereo PCM sample files')
