"""Export the continuous BWV 578 performance as a single fast-start MP4.
Run in Python with PyAV, numpy, Pillow, scipy. For the shipped edit use the default
selective Blender VSE cache. For a contiguous set of re-edited PNGs set FULL=1.
"""
import av,math,os,sys,struct,wave,time
import numpy as np
from av.video.reformatter import Colorspace,ColorRange,VideoReformatter
from PIL import Image
from fractions import Fraction
from pathlib import Path
from timeline import shots,TOTAL,FPS,TRACK,raw_frame,dimensions,check_timeline
D=Path(__file__).resolve().parent
M=Path(os.getenv('BWV_MEDIA',str(D))).resolve()
VSE=D/os.getenv('COMPOSED','conform')
FULL=os.getenv('FULL','0')=='1'
track=M/TRACK
RATE=48000
VT=Fraction(1,FPS);AT=Fraction(1,RATE)
SAMPLES=RATE//FPS
FILE='BWV578_教堂运镜版.mp4'
def signature(frame):
    # Also evaluated after decoding, to check the identity and order of every frame.
    return frame.reformat(width=192,height=108,format='gray').to_ndarray()
TAGS={
'title':'巴赫《g 小调小赋格》BWV 578 · 教堂运镜版',
'composer':'Johann Sebastian Bach',
'album':'Fugue in G minor, BWV 578',
'genre':'Classical',
'description':('巴赫《g 小调小赋格》BWV 578。根据 1891 年巴赫全集第 38 卷第 116 至 120 页制作。'
    'GrandOrgue demo sampleset V1 音管由 Lars Palo 录制。经移调、音栓混合、混响和动画同步处理。'),
'comment':('J. S. Bach • Fugue in G minor, BWV 578 • Bach-Gesellschaft Ausgabe, vol. XXXVIII, '
           'no. XVIII, ed. Ernst Naumann, Leipzig 1891, pp. 116–120. '
           'GrandOrgue demo sampleset V1 recorded by Lars Palo. '
           '© 2006 Milan Digital Audio LLC, © 2009–2015 GrandOrgue contributors. '
           'https://github.com/GrandOrgue/grandorgue/releases/tag/3.17.3-1 '
           'CC BY-SA 2.5 SE https://creativecommons.org/licenses/by-sa/2.5/se/ '
           'Samples decoded, transposed, combined as organ stops, mixed with reverb, '
           'faded and synchronized to a 3D animation.'),
}
def source(f):
    p=None if FULL else raw_frame(f)
    return M/p if p else VSE/('B_%04d.png'%f)
def pcm():
    with wave.open(str(track)) as wav:
        assert wav.getframerate()==RATE and wav.getsampwidth()==2 and wav.getnchannels()==2
        assert wav.getnframes()==SAMPLES*TOTAL
        return np.frombuffer(wav.readframes(wav.getnframes()),'<i2').reshape(-1,2).T.astype(np.float32)/32768.
def faststart(path):
    with path.open('rb') as fh:
        boxes=[];at=0
        while at+8<=path.stat().st_size:
            fh.seek(at)
            size,typ=struct.unpack('>I4s',fh.read(8))
            if size==1:size=int.from_bytes(fh.read(8),'big')
            if size<8:break
            boxes.append(typ);at+=size
        assert boxes.index(b'moov')<boxes.index(b'mdat')
def encode(paths,samples,dest,trial=False):
    assert len(paths)*SAMPLES==samples.shape[1] and samples.shape[0]==2
    assert dest.suffix=='.mp4' and not dest.exists(),dest
    dest.parent.mkdir(exist_ok=True,parents=True)
    with Image.open(paths[0]) as first:w,h=first.size
    assert trial or (w,h)==(1920,1080)
    wd=Path.cwd();os.chdir(dest.parent)
    begin=time.time()
    refs=np.empty((len(paths),108,192),dtype=np.uint8)
    try:
        with av.open(dest.name,'w',format='mp4',container_options={'movflags':'+faststart'}) as mp4:
            mp4.metadata.update(TAGS)
            if trial:mp4.metadata['title']=dest.stem
            v=mp4.add_stream('libx264',rate=FPS);vc=v.codec_context
            vc.width=w;vc.height=h;vc.pix_fmt='yuv420p'
            vc.time_base=VT;vc.gop_size=60
            vc.options={'crf':os.getenv('CRF','13'),'preset':os.getenv('PRESET','slow'),'threads':os.getenv('THREADS','8'),
                        'x264-params':'ref=5:aq-mode=3:aq-strength=0.84:vbv-maxrate=50000:vbv-bufsize=62500:colorprim=bt709:transfer=bt709:colormatrix=bt709'}
            vc.color_primaries=vc.color_trc=vc.colorspace=1;vc.color_range=1
            a=mp4.add_stream('aac',rate=RATE);ac=a.codec_context
            ac.layout='stereo';ac.format='fltp';ac.bit_rate=320000;ac.time_base=AT
            mp4.start_encoding()
            block=ac.frame_size or 1024;cursor=0
            converter=VideoReformatter()
            cuts={s['start'] for s in shots if not s['blend']}
            for i,path in enumerate(paths):
                with Image.open(path) as im:
                    assert im.size==(w,h) and im.mode=='RGB',path
                    rgb=av.VideoFrame.from_image(im)
                frame=converter.reformat(rgb,format='yuv420p',dst_colorspace=Colorspace.ITU709,
                         src_color_range=ColorRange.JPEG,dst_color_range=ColorRange.MPEG)
                frame.pts=i;frame.time_base=VT
                refs[i]=signature(frame)
                if not trial and i+1 in cuts:frame.pict_type=av.video.frame.PictureType.I
                for pkt in v.encode(frame):mp4.mux(pkt)
                while cursor<(i+1)*SAMPLES:
                    end=min(cursor+block,samples.shape[1])
                    buf=np.ascontiguousarray(samples[:,cursor:end])
                    audio=av.AudioFrame.from_ndarray(buf,format='fltp',layout='stereo')
                    audio.sample_rate=RATE;audio.pts=cursor;audio.time_base=AT
                    for pkt in a.encode(audio):mp4.mux(pkt)
                    cursor=end
                if (i+1)%150==0 or i+1==len(paths):
                    print('ENCODE',i+1,'/',len(paths),'%.1fs'%(time.time()-begin),flush=True)
            for stream in [v,a]:
                for pkt in stream.encode(None):mp4.mux(pkt)
    finally:
        os.chdir(wd)
    faststart(dest)
    np.save(dest.with_name('video_reference.npy'),refs,allow_pickle=False)
    with av.open(str(dest)) as container:
        v=container.streams.video[0];a=container.streams.audio[0]
        assert v.frames==len(paths) and v.average_rate==FPS
        assert abs(float(v.duration*v.time_base)-len(paths)/FPS)<.0001
        assert abs(float(a.duration*a.time_base)-len(paths)/FPS)<.001
        assert a.start_time==0 and v.start_time==0
        assert 'Lars Palo' in container.metadata['comment']
        assert v.codec_context.name=='h264' and a.codec_context.name=='aac'
    print('MP4 OK',dest,dest.stat().st_size,flush=True)
if __name__=='__main__':
    check_timeline()
    target=(D/os.getenv('MP4',FILE)).resolve()
    if target.exists():raise FileExistsError(target)
    frames=[source(f) for f in range(1,TOTAL+1)]
    for p in frames:assert dimensions(p)==(1920,1080,8,2),p
    tmp=target.with_name(target.stem+'_encoding.mp4')
    encode(frames,pcm(),tmp)
    tmp.rename(target)
    print('READY FOR DECODE CHECK',target,flush=True)
