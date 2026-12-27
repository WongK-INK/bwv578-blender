"""Encode B_0001.png through B_0300.png and a 10 s stereo WAV, then decode-check."""
from fractions import Fraction
from pathlib import Path
import argparse
import math
import os
import struct
import wave

import av
from av.video.reformatter import Colorspace, ColorRange, VideoReformatter
import numpy as np
from PIL import Image

FPS, RATE, SECONDS = 30, 48000, 10
N_FRAMES, N_SAMPLES = SECONDS * FPS, SECONDS * RATE
VIDEO_TB, AUDIO_TB = Fraction(1, FPS), Fraction(1, RATE)
TAGS = {
    "title": "巴赫《G 小调小赋格》BWV 578 | J. S. Bach — Fugue in G minor, BWV 578",
    "composer": "Johann Sebastian Bach",
    "genre": "Classical",
    "comment": (
        "GrandOrgue demo sampleset V1, recorded by Lars Palo. "
        "© 2006 Milan Digital Audio LLC, © 2009–2015 GrandOrgue contributors. "
        "CC BY-SA 2.5 SE https://creativecommons.org/licenses/by-sa/2.5/se/ "
        "Source https://github.com/GrandOrgue/grandorgue/releases/tag/3.17.3-1 "
        "Changes: decoded, retuned, layered as organ stops, reverberated, "
        "faded and synchronized with animation."
    ),
    "description": (
        "巴赫《G 小调小赋格》BWV 578 管风琴片段。"
        "使用 Lars Palo 录制的 GrandOrgue demo sampleset V1 单管采样，"
        "经解码、移调、音栓混合、混响、淡出及动画同步处理。"
        "采样许可为 CC BY-SA 2.5 SE。"
    ),
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def load_pcm(path):
    with wave.open(str(path), "rb") as wav:
        require((wav.getframerate(), wav.getnchannels(), wav.getsampwidth()) == (RATE, 2, 2),
                "Expected 48 kHz stereo 16-bit PCM WAV")
        require(wav.getnframes() == N_SAMPLES, "The supplied WAV must be 10 seconds long")
        raw = wav.readframes(N_SAMPLES)
    pcm = np.frombuffer(raw, dtype="<i2").reshape(N_SAMPLES, 2).T.astype(np.float32) / 32768
    require(np.any(pcm), "Silent WAV")
    return pcm


def encode(paths, pcm, dst, size):
    # A filename (instead of a Python file handle) lets FFmpeg reopen the MP4
    # for faststart's second pass. Use a local filename even on Windows.
    previous = Path.cwd()
    os.chdir(dst.parent)
    try:
        with av.open(dst.name, "w", format="mp4",
                     container_options={"movflags": "+faststart"}) as mp4:
            mp4.metadata.update(TAGS)
            video = mp4.add_stream("libx264", rate=FPS)
            video.codec_context.width, video.codec_context.height = size
            video.codec_context.pix_fmt = "yuv420p"
            vc = video.codec_context
            vc.time_base = VIDEO_TB
            vc.gop_size = FPS * 2
            vc.options = {"crf": "14", "preset": "medium", "threads": "6"}
            vc.color_primaries = vc.color_trc = vc.colorspace = 1
            vc.color_range = 1
            audio = mp4.add_stream("aac", rate=RATE)
            ac = audio.codec_context
            ac.layout = "stereo"
            ac.format = "fltp"
            ac.bit_rate = 320000
            ac.time_base = AUDIO_TB
            mp4.start_encoding()
            block = ac.frame_size or 1024
            converter = VideoReformatter()
            cursor = 0
            for index, path in enumerate(paths):
                with Image.open(path) as im:
                    require(im.size == size, f"Frame size changed at {path.name}")
                    rgb = av.VideoFrame.from_image(im.convert("RGB"))
                frame = converter.reformat(
                    rgb, format="yuv420p", dst_colorspace=Colorspace.ITU709,
                    src_color_range=ColorRange.JPEG, dst_color_range=ColorRange.MPEG,
                )
                frame.pts = index
                frame.time_base = VIDEO_TB
                for packet in video.encode(frame):
                    mp4.mux(packet)
                while cursor < (index + 1) * RATE // FPS:
                    end = min(cursor + block, N_SAMPLES)
                    data = np.ascontiguousarray(pcm[:, cursor:end])
                    sound = av.AudioFrame.from_ndarray(data, format="fltp", layout="stereo")
                    sound.sample_rate = RATE
                    sound.time_base = AUDIO_TB
                    sound.pts = cursor
                    for packet in audio.encode(sound):
                        mp4.mux(packet)
                    cursor = end
                if (index + 1) % 60 == 0:
                    print(f"Encoded {index+1}/{N_FRAMES}", flush=True)
            for stream in (video, audio):
                for packet in stream.encode(None):
                    mp4.mux(packet)
    finally:
        os.chdir(previous)


def verify(path, size):
    # Verify moov precedes mdat by reading ISO base media file box headers.
    with path.open("rb") as f:
        pos = 0
        boxes = []
        while pos + 8 <= path.stat().st_size:
            f.seek(pos)
            length, box = struct.unpack(">I4s", f.read(8))
            boxes.append(box)
            if length == 1:
                length = struct.unpack(">Q", f.read(8))[0]
            if length < 8:
                break
            pos += length
        require(boxes.index(b"moov") < boxes.index(b"mdat"), "MP4 faststart check failed")
    frames = samples = 0
    squares = np.zeros(2, dtype=np.float64)
    peak = 0.
    with av.open(str(path)) as check:
        require(len(check.streams.video) == len(check.streams.audio) == 1,
                "Expected one audio and one video track")
        v, a = check.streams.video[0], check.streams.audio[0]
        require(v.codec_context.name == "h264" and a.codec_context.name == "aac",
                "Unexpected output codecs")
        require(v.average_rate == FPS, "Unexpected output frame rate")
        require("Lars Palo" in check.metadata.get("comment", "")
                and "BWV 578" in check.metadata.get("title", ""), "Missing credits")
        seconds = check.duration / av.time_base
        require(abs(seconds - SECONDS) < .025, f"Unexpected duration {seconds}")
        require(abs(float(v.duration * v.time_base) - SECONDS) < .001,
                "Incorrect video track duration")
        require(abs(float(a.duration * a.time_base) - SECONDS) < .025,
                "Incorrect audio track duration")
        for frame in check.decode():
            require(not frame.is_corrupt, "Corrupt output frame")
            if isinstance(frame, av.VideoFrame):
                require((frame.width, frame.height) == size and frame.format.name == "yuv420p",
                        "Unexpected dimensions or pixel format")
                require(abs(frame.time - frames / FPS) < .0001, "Video timestamp discontinuity")
                frames += 1
            elif isinstance(frame, av.AudioFrame):
                require(frame.sample_rate == RATE and len(frame.layout.channels) == 2,
                        "Unexpected audio format")
                require(abs(frame.time - samples / RATE) < .0001, "Audio timestamp discontinuity")
                audio = frame.to_ndarray().astype(np.float64)
                if not frame.format.is_planar:
                    audio = audio.reshape(-1, 2).T
                audio = audio[:, :max(0, N_SAMPLES - samples)]
                squares += (audio ** 2).sum(axis=1)
                if audio.size:
                    peak = max(peak, float(np.max(np.abs(audio))))
                samples += frame.samples
    require(frames == N_FRAMES, f"Decoded only {frames} frames")
    # Last AAC block may include up to 1023 zero padding samples.
    require(N_SAMPLES <= samples < N_SAMPLES + 1024, f"Decoded {samples} audio samples/channel")
    rms = np.sqrt(squares / N_SAMPLES)
    require(np.all(np.isfinite(rms)) and np.min(rms) > .00001, "Silent or invalid AAC audio")
    db = 20 * np.log10(rms)
    print(f"PASS: {frames} frames, {size[0]}x{size[1]}, {FPS} fps, {seconds:.3f} s, "
          f"H.264 yuv420p, faststart, stereo AAC {RATE} Hz, "
          f"L/R RMS {db[0]:.2f}/{db[1]:.2f} dBFS, peak {20*math.log10(peak):.2f} dBFS, "
          f"{path.stat().st_size} bytes", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("wav", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    folder = args.folder.resolve(strict=True)
    dst = args.output.resolve()
    require(dst.suffix.lower() == ".mp4", "Use an MP4 destination")
    if dst.exists():
        raise FileExistsError(dst)
    paths = [folder / f"B_{i:04d}.png" for i in range(1, N_FRAMES + 1)]
    for path in paths:
        if not path.is_file():
            raise FileNotFoundError(path)
    with Image.open(paths[0]) as first:
        size = first.size
    require(all(n % 2 == 0 for n in size), "yuv420p requires an even width and height")
    pcm = load_pcm(args.wav)
    dst.parent.mkdir(exist_ok=True, parents=True)
    encode(paths, pcm, dst, size)
    verify(dst, size)


if __name__ == "__main__":
    main()
