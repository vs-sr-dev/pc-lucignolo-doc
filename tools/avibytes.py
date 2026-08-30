#!/usr/bin/env python3
"""avibytes.py -- how many of an AVI's bytes are picture and how many are sound.

`avi.py`, carried over from pc-bloodandlace-doc, reports the headers: codec,
resolution, frame rate, declared bit rates. This asks the one question those
headers do not answer directly, which on this disc turns out to matter: the
video is compressed with a 1991 codec and the audio is not compressed at all,
so the split between the two streams is a real proportion rather than a
curiosity.

It walks the `movi` list and adds up chunk payloads by stream suffix -- `wb`
for audio, `dc`/`db` for video -- and reports what is left over as container
overhead. It decodes nothing.

Usage:
    python tools/avibytes.py DIR
"""
import mmap
import os
import struct
import sys


def split(path):
    f = open(path, "rb")
    m = mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ)
    i = m.find(b"movi")
    if i < 0:
        m.close()
        f.close()
        return None
    listsz = struct.unpack_from("<I", m, i - 4)[0]
    end = min(i + listsz, len(m))
    o = i + 4
    audio = video = frames = 0
    while o + 8 <= end:
        cid = m[o:o + 4]
        cs = struct.unpack_from("<I", m, o + 4)[0]
        if o + 8 + cs > len(m):
            break
        if cid[2:] == b"wb":
            audio += cs
        elif cid[2:] in (b"dc", b"db"):
            video += cs
            frames += 1
        o += 8 + cs + (cs & 1)
    # the second `strf` is the audio format chunk
    j = m.find(b"strf", m.find(b"strf") + 4)
    tag, ch, rate, bps, align, bits = struct.unpack_from("<HHIIHH", m, j + 8)
    size = len(m)
    m.close()
    f.close()
    return audio, video, frames, rate, ch, bits, size


def main():
    root = sys.argv[1]
    names = sorted(f for f in os.listdir(root) if f.lower().endswith(".avi"))
    ta = tv = tb = tf = 0
    print("%-16s %11s %11s %8s %8s %7s %5s %5s"
          % ("file", "audio B", "video B", "audio %", "frames", "a.rate",
             "ch", "bits"))
    for n in names:
        r = split(os.path.join(root, n))
        if not r:
            print("%-16s  no movi list" % n)
            continue
        a, v, fr, rate, ch, bits, size = r
        print("%-16s %11d %11d %7.2f%% %8d %7d %5d %5d"
              % (n, a, v, 100.0 * a / size, fr, rate, ch, bits))
        ta += a
        tv += v
        tb += size
        tf += fr
    print()
    print("files                : %d" % len(names))
    print("total bytes          : %d" % tb)
    print("audio bytes          : %d   %.3f %%" % (ta, 100.0 * ta / tb))
    print("video bytes          : %d   %.3f %%" % (tv, 100.0 * tv / tb))
    print("container overhead   : %d   %.3f %%"
          % (tb - ta - tv, 100.0 * (tb - ta - tv) / tb))
    print("frames               : %d" % tf)
    print("bytes of picture per frame : %.0f" % (tv / float(tf)))


if __name__ == "__main__":
    main()
