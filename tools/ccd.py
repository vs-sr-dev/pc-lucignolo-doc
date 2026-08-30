#!/usr/bin/env python3
"""ccd.py - read a CloneCD .ccd descriptor (and its .cue sibling).

A .ccd is a Windows INI file holding the disc's table of contents as CloneCD
read it out of the lead-in: one [Entry N] section per Q-mode-1 lead-in item.
This tool parses it, decodes the point codes, re-derives every PLBA from its
own PMIN/PSEC/PFRAME so the file can be checked against itself, and prints
the disc geometry the rest of the session depends on.

Usage:
    python tools/ccd.py PATH.ccd [--cue PATH.cue] [--raw]

Nothing here is CloneCD-specific beyond the section names; the semantics are
ECMA-130 / Red Book lead-in Q.
"""

import argparse
import os
import sys


# Lead-in Q "point" codes that are not track numbers.
POINTS = {
    0xA0: "first track number / disc type",
    0xA1: "last track number",
    0xA2: "start of lead-out",
    0xB0: "multi-session next-session pointer",
    0xC0: "ATIP / optimum power (recordable)",
}

# A0's PSEC field carries the disc type, per ECMA-130 / MMC.
DISC_TYPES = {
    0x00: "CD-DA or CD-ROM (Mode 1)",
    0x10: "CD-i",
    0x20: "CD-ROM XA",
}


def msf_to_lba(m, s, f):
    """MSF -> LBA, with the standard 150-sector (2 second) lead-in offset."""
    return (m * 60 + s) * 75 + f - 150


def lba_to_msf(lba):
    v = lba + 150
    return v // (60 * 75), (v // 75) % 60, v % 75


def parse_ini(path):
    """Minimal INI reader that keeps section order and does not lowercase."""
    sections = []
    cur = None
    with open(path, "rb") as fh:
        data = fh.read()
    text = data.decode("latin-1")
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        if line.startswith("[") and line.endswith("]"):
            cur = (line[1:-1], {})
            sections.append(cur)
        elif "=" in line and cur is not None:
            k, _, v = line.partition("=")
            cur[1][k.strip()] = v.strip()
        elif cur is not None:
            # "INDEX 1=0" style keys are handled above; anything else is kept
            # verbatim under a numeric key so nothing is silently dropped.
            cur[1]["_line%d" % len(cur[1])] = line
    return sections, data


def as_int(v):
    v = v.strip()
    try:
        return int(v, 16) if v.lower().startswith("0x") else int(v)
    except ValueError:
        return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("ccd")
    ap.add_argument("--cue", help="also parse and echo the cue sheet")
    ap.add_argument("--raw", action="store_true", help="echo the file verbatim")
    args = ap.parse_args()

    sections, raw = parse_ini(args.ccd)
    size = os.path.getsize(args.ccd)

    print("=" * 72)
    print("CCD  %s" % args.ccd)
    print("     %d bytes, %d sections, line ending %s"
          % (size, len(sections),
             "CRLF" if b"\r\n" in raw else "LF"))
    print("=" * 72)

    if args.raw:
        sys.stdout.write(raw.decode("latin-1"))
        print("=" * 72)

    flat = {}
    for name, kv in sections:
        for k, v in kv.items():
            flat.setdefault(name, {})[k] = v

    # --- global properties -------------------------------------------------
    print()
    print("-- header ------------------------------------------------------")
    for sect in ("CloneCD", "Disc"):
        for k, v in flat.get(sect, {}).items():
            note = ""
            if k == "DataTracksScrambled":
                note = ("  <- 0 = image is descrambled, readable as-is"
                        if v == "0" else "  <- 1 = SCRAMBLED, must be unscrambled")
            if k == "CDTextLength":
                note = "  <- no CD-TEXT in the lead-in" if v == "0" else ""
            if k == "Version":
                note = "  <- CloneCD .ccd format version"
            print("  [%s] %-22s %s%s" % (sect, k, v, note))

    for name, kv in sections:
        if name.startswith("Session "):
            print()
            print("-- %s ---------------------------------------------------" % name)
            for k, v in kv.items():
                note = ""
                if k == "PreGapMode":
                    note = "  <- pre-gap sectors are Mode %s" % v
                if k == "PreGapSubC":
                    note = ("  <- pre-gap subchannel present"
                            if v == "1" else "  <- pre-gap subchannel absent")
                print("  %-22s %s%s" % (k, v, note))

    # --- TOC entries -------------------------------------------------------
    entries = [(n, kv) for n, kv in sections if n.startswith("Entry ")]
    print()
    print("-- TOC: %d entries ---------------------------------------------"
          % len(entries))
    print()
    print("  %-8s %-6s %-5s %-8s %-7s %-11s %-11s" %
          ("entry", "point", "ADR", "control", "trackno", "P (MSF)", "PLBA"))
    print("  " + "-" * 66)

    leadout = None
    first_track = last_track = None
    disc_type = None
    track_starts = {}

    for name, kv in entries:
        point = as_int(kv.get("Point", "0"))
        adr = as_int(kv.get("ADR", "0"))
        ctl = as_int(kv.get("Control", "0"))
        tno = as_int(kv.get("TrackNo", "0"))
        pmin = as_int(kv.get("PMin", "0"))
        psec = as_int(kv.get("PSec", "0"))
        pfrm = as_int(kv.get("PFrame", "0"))
        plba = as_int(kv.get("PLBA", "0"))

        derived = msf_to_lba(pmin, psec, pfrm)
        flag = "" if derived == plba else "  PLBA MISMATCH (derived %d)" % derived

        print("  %-8s 0x%02x   0x%02x  0x%02x     %-7d %02d:%02d:%02d     %-11d%s"
              % (name.split()[1], point, adr, ctl, tno,
                 pmin, psec, pfrm, plba, flag))

        if point == 0xA0:
            first_track, disc_type = pmin, psec
        elif point == 0xA1:
            last_track = pmin
        elif point == 0xA2:
            leadout = plba
        elif 1 <= point <= 99:
            track_starts[point] = plba

    # --- decoded -----------------------------------------------------------
    print()
    print("-- decoded -----------------------------------------------------")
    for name, kv in entries:
        point = as_int(kv.get("Point", "0"))
        if point in POINTS:
            print("  point 0x%02x   %s" % (point, POINTS[point]))
        elif 1 <= point <= 99:
            print("  point 0x%02x   track %d starts at LBA %d (%02d:%02d:%02d)"
                  % (point, point, track_starts[point],
                     *lba_to_msf(track_starts[point])))
    print()
    if first_track is not None:
        print("  first track          %d" % first_track)
    if last_track is not None:
        print("  last track           %d" % last_track)
    if disc_type is not None:
        print("  disc type (A0 PSEC)  0x%02x = %s"
              % (disc_type, DISC_TYPES.get(disc_type, "UNKNOWN")))
    if leadout is not None:
        m, s, f = lba_to_msf(leadout)
        print("  lead-out             LBA %d (%02d:%02d:%02d)" % (leadout, m, s, f))
        print("  addressable sectors  %d  (LBA 0 .. %d)" % (leadout, leadout - 1))
        print("  = raw bytes @2352    %d" % (leadout * 2352))
        print("  = subchannel @96     %d" % (leadout * 96))
        print("  = user bytes @2048   %d" % (leadout * 2048))
        mins = leadout / 75.0 / 60.0
        print("  playing time         %.2f minutes" % mins)

    # --- control nibble ----------------------------------------------------
    print()
    print("-- control nibble, per entry -----------------------------------")
    for name, kv in entries:
        ctl = as_int(kv.get("Control", "0"))
        bits = []
        bits.append("data track" if ctl & 0x04 else "audio track")
        bits.append("4-channel" if ctl & 0x08 else "2-channel")
        bits.append("copy permitted" if ctl & 0x02 else "copy prohibited")
        if not (ctl & 0x04):
            bits.append("pre-emphasis" if ctl & 0x01 else "no pre-emphasis")
        else:
            bits.append("incremental" if ctl & 0x01 else "uninterrupted data")
        print("  %-8s 0x%02x  %s" % (name.split()[1], ctl, ", ".join(bits)))

    # --- track section -----------------------------------------------------
    for name, kv in sections:
        if name.startswith("TRACK "):
            print()
            print("-- [%s] --------------------------------------------------" % name)
            for k, v in kv.items():
                print("  %-22s %s" % (k, v))

    # --- cue ---------------------------------------------------------------
    if args.cue:
        with open(args.cue, "rb") as fh:
            cue = fh.read()
        print()
        print("=" * 72)
        print("CUE  %s" % args.cue)
        print("     %d bytes, line ending %s"
              % (len(cue), "CRLF" if b"\r\n" in cue else "LF"))
        print("=" * 72)
        for line in cue.decode("latin-1").splitlines():
            print("  |%s|" % line)
        print()
        for line in cue.decode("latin-1").splitlines():
            t = line.strip()
            if t.upper().startswith("FILE "):
                named = t.split('"')[1] if '"' in t else t.split()[1]
                actual = os.path.basename(args.ccd).rsplit(".", 1)[0] + ".img"
                print("  FILE names            %r" % named)
                print("  image beside the ccd  %r" % actual)
                if named.lower() != actual.lower():
                    print("  ** the cue sheet does not name this image **")


if __name__ == "__main__":
    main()
