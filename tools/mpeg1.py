#!/usr/bin/env python3
"""mpeg1.py - read MPEG-1 system streams: headers, indices, no decoding.

Modelled on avi.py and mp3.py from the two previous discs in this collection:
it walks the container and the elementary-stream headers and reports what the
encoder was told to do. It never reconstructs a picture.

Two mistakes are designed out of this tool, because the first version made
both of them:

  1. **It does not search for start codes.** `00 00 01` occurs by chance
     inside compressed video and audio payload, and searching for it produced
     phantom pictures and phantom audio frames. The demultiplexer walks pack
     by pack and packet by packet from byte 0, using each packet's own length
     field, and reports how many bytes were not where a start code should
     have been. On these files that count is zero.
  2. **The audio syncword is twelve bits, not eleven.** Reading eleven is the
     MPEG-2.5 convention; on an ISO 11172-3 header it shifts every subsequent
     field by one bit and turns Layer II 384 kbit/s 48 kHz into Layer I
     224 kbit/s 44.1 kHz, which is wrong and looks fine. The frame length the
     header predicts is the thing that catches it: the distance between real
     syncwords in the file is 1,152 bytes and only one reading explains that.

Structures read:

  pack header      00 00 01 BA   SCR, and the mux rate in units of 50 byte/s
  system header    00 00 01 BB   the stream table and the STD buffer bounds
  PES packet       00 00 01 Ex   video, 00 00 01 Cx audio, with PTS/DTS
  sequence header  00 00 01 B3   size, aspect, frame rate, bit rate, VBV
  GOP header       00 00 01 B8   time code, closed/broken flags
  picture header   00 00 01 00   temporal reference and I/P/B
  audio frame      FF Fx         layer, bit rate, sampling rate, channel mode

Usage:
    python tools/mpeg1.py FILE...            summary per file, plus a table
    python tools/mpeg1.py FILE... --gop      GOP time codes
    python tools/mpeg1.py FILE --extract DIR  write the elementary streams out
"""

import argparse
import os

FRAME_RATES = {1: 24000 / 1001.0, 2: 24.0, 3: 25.0, 4: 30000 / 1001.0,
               5: 30.0, 6: 50.0, 7: 60000 / 1001.0, 8: 60.0}

# MPEG-1 pel aspect ratio table (ISO 11172-2, table 2-3). The value is the
# pel's height/width, so the displayed aspect is (w/h) / par.
ASPECT = {1: "1.0000 (square pel)", 2: "0.6735", 3: "0.7031 (16:9, 625 line)",
          4: "0.7615", 5: "0.8055", 6: "0.8437", 7: "0.8935",
          8: "0.9157 (4:3, 625 line)", 9: "0.9815", 10: "1.0255",
          11: "1.0695", 12: "1.0950", 13: "1.1575", 14: "1.2015"}

AUDIO_LAYER = {1: "III", 2: "II", 3: "I"}
L1_BITRATE = [None, 32, 64, 96, 128, 160, 192, 224, 256, 288, 320, 352, 384,
              416, 448, None]
L2_BITRATE = [None, 32, 48, 56, 64, 80, 96, 112, 128, 160, 192, 224, 256,
              320, 384, None]
L3_BITRATE = [None, 32, 40, 48, 56, 64, 80, 96, 112, 128, 160, 192, 224,
              256, 320, None]
SAMPLE_RATE = {0: 44100, 1: 48000, 2: 32000}
MODE = {0: "stereo", 1: "joint stereo", 2: "dual channel", 3: "mono"}
PICTYPE = {1: "I", 2: "P", 3: "B", 4: "D"}


class Bits(object):
    """MSB-first bit reader."""

    def __init__(self, buf, pos=0):
        self.buf = buf
        self.pos = pos * 8

    def read(self, n):
        v = 0
        for _ in range(n):
            byte = self.pos >> 3
            if byte >= len(self.buf):
                raise EOFError
            v = (v << 1) | ((self.buf[byte] >> (7 - (self.pos & 7))) & 1)
            self.pos += 1
        return v


# ------------------------------------------------------------------ demux
def demux(path):
    """Walk the program stream sequentially and split it into elementary
    streams. Returns (streams, stats)."""
    with open(path, "rb") as fh:
        d = fh.read()
    p = 0
    streams = {}
    st = {"size": len(d), "packs": 0, "system_headers": 0, "padding": 0,
          "desync": 0, "end_code": False, "mux_rates": {}, "std": {},
          "scr_first": None, "scr_last": None, "packets": {},
          "pack_spacing": {}, "pts_first": {}, "pts_last": {}}
    prev_pack = None
    while p + 4 <= len(d):
        if d[p:p + 3] != b"\x00\x00\x01":
            st["desync"] += 1
            p += 1
            continue
        code = d[p + 3]

        if code == 0xBA:                                   # pack header
            st["packs"] += 1
            if prev_pack is not None:
                g = p - prev_pack
                st["pack_spacing"][g] = st["pack_spacing"].get(g, 0) + 1
            prev_pack = p
            r = Bits(d[p:p + 12], 4)
            if r.read(4) == 0b0010:
                scr = r.read(3)
                r.read(1)
                scr = (scr << 15) | r.read(15)
                r.read(1)
                scr = (scr << 15) | r.read(15)
                r.read(1)
                r.read(1)
                mux = r.read(22)
                st["mux_rates"][mux] = st["mux_rates"].get(mux, 0) + 1
                if st["scr_first"] is None:
                    st["scr_first"] = scr
                st["scr_last"] = scr
            p += 12
            continue

        if code == 0xB9:                                   # ISO 11172 end
            st["end_code"] = True
            p += 4
            break

        if code < 0xBB:                                    # not a packet
            st["desync"] += 1
            p += 1
            continue

        if p + 6 > len(d):
            break
        n = (d[p + 4] << 8) | d[p + 5]
        body = d[p + 6:p + 6 + n]
        p += 6 + n
        st["packets"][code] = st["packets"].get(code, 0) + 1

        if code == 0xBB:                                   # system header
            st["system_headers"] += 1
            i = 6
            while i + 2 < len(body):
                sid = body[i]
                if not sid & 0x80:
                    break
                bound = ((body[i + 1] & 0x1F) << 8) | body[i + 2]
                st["std"][sid] = bound * (1024 if body[i + 1] & 0x20 else 128)
                i += 3
            continue
        if code == 0xBE:                                   # padding
            st["padding"] += n
            continue

        j = 0
        while j < len(body) and body[j] == 0xFF:
            j += 1
        if j + 1 < len(body) and (body[j] & 0xC0) == 0x40:
            j += 2
        if j < len(body):
            c = body[j]
            if (c & 0xF0) == 0x20 and j + 5 <= len(body):
                r = Bits(body, j)
                r.read(4)
                v = r.read(3)
                r.read(1)
                v = (v << 15) | r.read(15)
                r.read(1)
                v = (v << 15) | r.read(15)
                st["pts_first"].setdefault(code, v)
                st["pts_last"][code] = v
                j += 5
            elif (c & 0xF0) == 0x30 and j + 10 <= len(body):
                r = Bits(body, j)
                r.read(4)
                v = r.read(3)
                r.read(1)
                v = (v << 15) | r.read(15)
                r.read(1)
                v = (v << 15) | r.read(15)
                st["pts_first"].setdefault(code, v)
                st["pts_last"][code] = v
                j += 10
            elif c == 0x0F:
                j += 1
        streams.setdefault(code, bytearray()).extend(body[j:])

    return {k: bytes(v) for k, v in streams.items()}, st


# ------------------------------------------------------------------ video
def parse_video(es):
    out = {"sequences": {}, "gops": [], "pictures": {}, "count": 0,
           "first_seq_offset": None}
    p = 0
    while True:
        p = es.find(b"\x00\x00\x01", p)
        if p < 0 or p + 4 > len(es):
            break
        code = es[p + 3]
        if code == 0xB3 and p + 12 <= len(es):
            r = Bits(es, p + 4)
            rec = (r.read(12), r.read(12), r.read(4), r.read(4), r.read(18),
                   (r.read(1), r.read(10))[1], r.read(1))
            out["sequences"][rec] = out["sequences"].get(rec, 0) + 1
            if out["first_seq_offset"] is None:
                out["first_seq_offset"] = p
        elif code == 0xB8 and p + 8 <= len(es):
            r = Bits(es, p + 4)
            out["gops"].append((r.read(1), r.read(5), r.read(6),
                                (r.read(1), r.read(6))[1], r.read(6),
                                r.read(1), r.read(1)))
        elif code == 0x00 and p + 6 <= len(es):
            r = Bits(es, p + 4)
            r.read(10)
            t = r.read(3)
            out["pictures"][t] = out["pictures"].get(t, 0) + 1
            out["count"] += 1
        p += 4
    return out


# ------------------------------------------------------------------ audio
def decode_audio_header(h):
    """ISO 11172-3 frame header. The syncword is twelve bits."""
    if len(h) < 4:
        return None
    r = Bits(h, 0)
    if r.read(12) != 0xFFF:
        return None
    ident = r.read(1)
    layer = r.read(2)
    prot = r.read(1)
    bri = r.read(4)
    sfi = r.read(2)
    pad = r.read(1)
    r.read(1)
    mode = r.read(2)
    ext = r.read(2)
    cop = r.read(1)
    orig = r.read(1)
    emph = r.read(2)
    table = {3: L1_BITRATE, 2: L2_BITRATE, 1: L3_BITRATE}.get(layer)
    if table is None or table[bri] is None or sfi not in SAMPLE_RATE:
        return None
    br = table[bri] * 1000
    sr = SAMPLE_RATE[sfi]
    if layer == 3:
        length = (12 * br // sr + pad) * 4
        spf = 384
    else:
        length = 144 * br // sr + pad
        spf = 1152
    return {"version": "MPEG-1" if ident else "MPEG-2",
            "layer": AUDIO_LAYER[layer], "bitrate_kbps": table[bri],
            "sample_rate": sr, "mode": MODE[mode], "mode_ext": ext,
            "protected": not prot, "padding": pad, "copyright": cop,
            "original": orig, "emphasis": emph,
            "frame_bytes": length, "samples_per_frame": spf}


def parse_audio(es):
    """Chain frames from the first header whose next six successors land
    exactly where their length fields say."""
    start = None
    for k in range(0, min(len(es), 1 << 16)):
        h = decode_audio_header(es[k:k + 4])
        if not h:
            continue
        kk, ok = k, True
        for _ in range(6):
            hh = decode_audio_header(es[kk:kk + 4])
            if not hh:
                ok = False
                break
            kk += hh["frame_bytes"]
        if ok:
            start = k
            break
    if start is None:
        return None
    k = start
    n = 0
    samples = 0
    kinds = {}
    while True:
        h = decode_audio_header(es[k:k + 4])
        if not h:
            break
        key = (h["version"], h["layer"], h["bitrate_kbps"], h["sample_rate"],
               h["mode"], h["protected"], h["frame_bytes"])
        kinds[key] = kinds.get(key, 0) + 1
        n += 1
        samples += h["samples_per_frame"]
        k += h["frame_bytes"]
    sr = sorted(kinds, key=lambda x: -kinds[x])[0][3]
    return {"start": start, "frames": n, "samples": samples,
            "seconds": samples / float(sr), "end": k, "kinds": kinds,
            "coverage": (k - start) / float(len(es)) if es else 0}


# ------------------------------------------------------------------ report
def analyse(path):
    streams, st = demux(path)
    r = {"path": path, "st": st, "streams": {}}
    for sid, es in streams.items():
        if 0xE0 <= sid <= 0xEF:
            r["streams"][sid] = ("video", len(es), parse_video(es))
        elif 0xC0 <= sid <= 0xDF:
            r["streams"][sid] = ("audio", len(es), parse_audio(es))
        else:
            r["streams"][sid] = ("other", len(es), None)
    return r


def report(r, show_gop=False):
    st = r["st"]
    print("=" * 74)
    print("%s   %d bytes" % (r["path"], st["size"]))
    print("=" * 74)
    print("-- container")
    print("   packs                       %d" % st["packs"])
    print("   system headers              %d" % st["system_headers"])
    print("   bytes not at a start code   %d" % st["desync"])
    print("   padding stream bytes        %d" % st["padding"])
    print("   ISO 11172 end code          %s" % st["end_code"])
    for mux, n in sorted(st["mux_rates"].items(), key=lambda kv: -kv[1])[:3]:
        print("   mux rate                    %d x 50 = %d byte/s = %d bit/s "
              "(x%d)" % (mux, mux * 50, mux * 400, n))
    for g, n in sorted(st["pack_spacing"].items(), key=lambda kv: -kv[1])[:3]:
        print("   pack spacing                %d bytes (x%d)" % (g, n))
    for sid, b in sorted(st["std"].items()):
        print("   stream 0x%02X STD buffer      %d bytes" % (sid, b))
    if st["scr_first"] is not None:
        print("   SCR span                    %.2f s"
              % ((st["scr_last"] - st["scr_first"]) / 90000.0))

    for sid in sorted(r["streams"]):
        kind, n, info = r["streams"][sid]
        print()
        print("-- stream 0x%02X  %s  %d bytes, %d packets"
              % (sid, kind, n, st["packets"].get(sid, 0)))
        if kind == "video" and info:
            for rec, cnt in info["sequences"].items():
                w, h, ar, fr, br, vbv, cp = rec
                fps = FRAME_RATES.get(fr)
                print("   %dx%d  aspect code %d = %s  %s fps  %d bit/s  "
                      "VBV %d x 2048 B  constrained=%d   (x%d sequence "
                      "headers)"
                      % (w, h, ar, ASPECT.get(ar, "?"),
                         ("%.3f" % fps) if fps else "code %d" % fr,
                         br * 400, vbv, cp, cnt))
            tot = info["count"]
            print("   pictures                    %d" % tot)
            for t in sorted(info["pictures"]):
                print("     %-24s  %d  (%.2f %%)"
                      % (PICTYPE.get(t, "type %d" % t), info["pictures"][t],
                         100.0 * info["pictures"][t] / tot))
            print("   GOP headers                 %d" % len(info["gops"]))
            if info["gops"]:
                print("   pictures per GOP            %.2f"
                      % (tot / float(len(info["gops"]))))
                print("   closed GOPs                 %d / %d"
                      % (sum(1 for g in info["gops"] if g[5]),
                         len(info["gops"])))
                print("   broken-link GOPs            %d"
                      % sum(1 for g in info["gops"] if g[6]))
                f = info["gops"][0]
                l = info["gops"][-1]
                print("   first GOP time code         %02d:%02d:%02d:%02d"
                      % (f[1], f[2], f[3], f[4]))
                print("   last GOP time code          %02d:%02d:%02d:%02d"
                      % (l[1], l[2], l[3], l[4]))
                if show_gop:
                    print("   first ten                   %s"
                          % ", ".join("%02d:%02d:%02d:%02d"
                                      % (g[1], g[2], g[3], g[4])
                                      for g in info["gops"][:10]))
            fps = None
            for rec in info["sequences"]:
                fps = FRAME_RATES.get(rec[3])
                break
            if fps:
                print("   duration from frame count   %.2f s" % (tot / fps))
        elif kind == "audio" and info:
            print("   frames                      %d" % info["frames"])
            print("   duration                    %.2f s" % info["seconds"])
            print("   frame chain covers          %.4f %% of the payload"
                  % (100.0 * info["coverage"]))
            for k, c in sorted(info["kinds"].items(), key=lambda kv: -kv[1]):
                print("   %s Layer %s, %d kbit/s, %d Hz, %s, CRC=%s, "
                      "frame %d bytes   (x%d)"
                      % (k[0], k[1], k[2], k[3], k[4], k[5], k[6], c))
        elif kind == "audio":
            print("   no frame chain found")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("files", nargs="+")
    ap.add_argument("--gop", action="store_true")
    ap.add_argument("--extract")
    a = ap.parse_args()

    if a.extract:
        for path in a.files:
            streams, st = demux(path)
            base = os.path.basename(path)
            for sid, es in streams.items():
                ext = "m1v" if 0xE0 <= sid <= 0xEF else "mp2"
                out = os.path.join(a.extract, "%s.%02X.%s" % (base, sid, ext))
                d = os.path.dirname(out)
                if d and not os.path.isdir(d):
                    os.makedirs(d)
                with open(out, "wb") as fh:
                    fh.write(es)
                print("wrote %s  %d bytes" % (out, len(es)))
        return

    rows = []
    for path in a.files:
        r = analyse(path)
        report(r, a.gop)
        print()
        vid = [(s, i) for s, (k, n, i) in r["streams"].items() if k == "video"]
        aud = [(s, i) for s, (k, n, i) in r["streams"].items() if k == "audio"]
        if vid and vid[0][1]:
            info = vid[0][1]
            fps = 25.0
            for rec in info["sequences"]:
                fps = FRAME_RATES.get(rec[3], 25.0)
                break
            g = info["gops"]
            rows.append((os.path.basename(path), r["st"]["size"],
                         info["count"], info["count"] / fps, len(g),
                         "%02d:%02d:%02d:%02d" % (g[0][1], g[0][2], g[0][3],
                                                  g[0][4]) if g else "",
                         "%02d:%02d:%02d:%02d" % (g[-1][1], g[-1][2], g[-1][3],
                                                  g[-1][4]) if g else "",
                         len(aud)))

    if len(rows) > 1:
        print("=" * 74)
        print("ALL %d FILES" % len(rows))
        print("=" * 74)
        print("%-10s %11s %7s %9s %6s  %-13s %-13s %s"
              % ("file", "bytes", "pics", "seconds", "GOPs",
                 "first GOP tc", "last GOP tc", "audio"))
        for row in rows:
            print("%-10s %11d %7d %9.2f %6d  %-13s %-13s %d"
                  % row)
        print("%-10s %11d %7d %9.2f %6d"
              % ("TOTAL", sum(r[1] for r in rows), sum(r[2] for r in rows),
                 sum(r[3] for r in rows), sum(r[4] for r in rows)))


if __name__ == "__main__":
    main()
