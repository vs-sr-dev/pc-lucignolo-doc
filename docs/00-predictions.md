# 00 — Predictions

Written **before** any byte of `Lucignolo Il Videogioco.iso` was read by any
tool in this session, and **never edited afterwards**. Scored in
[the prediction-scoring chapter](14-prediction-scoring.md); wrong ones stay
where they are.

## What was already known when these were written

The session brief handed over a set of starting figures — three volume
descriptors, the eight-file tree with its sizes and dates, the `%/@` Joliet
escape, the 544,319-versus-544,320 sector discrepancy, the all-zero root
directory record date, the `WWW.BURN4FREE.COM` application identifier, the
`MZP` header and `zlb\x1a` overlay of `Lucignolo.exe`, and the Inno Setup
5.2.1 identification. **Those are not predictions.** They are somebody else's
measurements, and every one of them is re-derived in the chapters with the
command that reproduces it.

What follows is only what was *not* handed over: what the re-derivation might
disagree about, and — overwhelmingly — what is inside the 1,078,935,840-byte
installer, which nobody in this session had opened when this file was saved.

The user has confirmed, before measuring, that **no pressed original disc
exists for this session**. Predictions about disc provenance are therefore
predictions about what the image alone can and cannot support, not about the
product.

## Lessons carried forward from the scoring of the previous three discs

- Nine wrong predictions on *Grande Fratello* used the word **"every"**. A
  universal quantifier over a large sample is destroyed by one bad bit. Where
  a claim below means "the overwhelming majority", it says so with a number.
- Eight wrong predictions there **got the shape right and the value wrong**.
  That is the correct way to fail, so the numbers below are written out even
  where a range would be safer.
- The specific trap for this disc: writing "as on *Grande Fratello*" and
  calling it a prediction when it is a memory. Where a clause below is
  explicitly an analogy to an earlier disc, it is marked **[analogy]** so that
  the scoring can count how often reaching for the previous disc actually
  worked.

---

## A. The image, the volume, the descriptors

**P01.** The image is exactly 544,320 sectors of 2,048 bytes with no
remainder, and contains no sync patterns, no sector headers, no EDC/ECC and
no subchannel: `rawsect.py`, `ccd.py` and `subch.py` will have nothing to
read. **This is a regression in what is knowable relative to
`pc-grandefratello-doc`, and it goes on page one.**

**P02.** Re-derivation confirms three descriptors at sectors 16, 17 and 18:
primary, supplementary, terminator.

**P03.** The supplementary descriptor's escape sequence is `%/@`, which is
**UCS-2 Level 1** — the weakest of the three Joliet levels (`%/C` is Level 2,
`%/E` is Level 3, and `%/E` was what the other three discs used).

**P04.** Nothing observable changes as a consequence of P03. All eight names
are plain ASCII, none needs a character outside Level 1, and the Joliet tree
and the ISO tree will name the same eight files. The escape is a default of
whatever wrote the image, not a decision.

**P05.** At least two of the eight names differ between the ISO 9660 tree and
the Joliet tree, because `directx_9c_redist.exe` and `logo_installer.bmp`
cannot survive 8.3.

**P06.** The ISO 9660 names carry a `;1` version suffix.

**P07.** Volume space size is 544,319 sectors — one fewer than the image
holds.

**P08.** Sector 544,319, the one beyond the declared volume, is **not**
padding of a recognisable kind: it is stale buffer content, and a
non-trivial fraction of its bytes will also be found somewhere inside one of
the three files that sit at the end of the image (`Lucignolo.ico`,
`autorun.inf`, `setup.exe`).

**P09.** The 121 zero sectors at LBAs 29–149 exist because the first file
extent begins at **LBA 150**, and 150 is the Red Book two-second pre-gap
expressed in sectors. Burn4Free reserves it inside the image instead of
leaving it to the burn.

**P10.** There is therefore **no 155-sector zero tail** on this disc — the
signature that `pc-bloodandlace-doc` attributed to Nero and that
`pc-grandefratello-doc` reduced to "150 post-gap + 5 unexplained" does not
appear here in any form.

**P11.** The five unexplained sectors stay unexplained. A fourth disc with a
different shape is a fourth data point, not a fourth leg of a theory, and
this chapter set will say so rather than proposing one. **[analogy]**

**P12.** The root directory record's seven date bytes are all zero in the
**primary** descriptor.

**P13.** The root directory record's date is *also* all zero in the
**supplementary** (Joliet) descriptor — i.e. it is one code path in the
writer, not one field it forgot.

**P14.** The two `.` / `..` records inside each directory are what account for
two of the 124 unclaimed sectors, exactly as on the previous disc: an artefact
of how the census attributes extents, not a hole in the image. **[analogy]**

**P15.** Unclaimed sectors total 124 in four runs, and none of the four is a
gap *between* two files: file extents are contiguous with no inter-file
padding.

## B. The two clocks

**P16.** The PVD's timezone field is **0** (GMT) and the directory records'
timezone field is **4** quarter-hours (UTC+1).

**P17.** The directory records are right and the PVD field is the writer's
un-filled default: the eight file datetimes are **Italian local time**
(CET, UTC+1 in November and CEST, UTC+2 in April–August).

**P18.** The PVD's own creation datetime, `2007-11-29 12:36:16`, is also
written in **local time** despite the GMT flag. Read as local it falls
**after** the newest file datetime (`autorun.inf`, 11:11:56 the same day);
read as UTC it would fall 1h24m after it in local terms, which is also
possible — so this prediction is that a *third* clock inside the Inno
installer or `setup.exe` will break the tie in favour of local.

**P19.** The Inno Setup payload contains at least one internal timestamp
(setup header build time, or a `TSetupFileEntry` source timestamp) that can be
compared against the ISO directory records.

**P20.** Those internal timestamps are stored in **UTC** by Inno and will be
one hour behind the corresponding ISO directory record for the same file, if
any file appears in both.

**P21.** The conclusion sent back to `pc-grandefratello-doc` is that its
timezone inference is **sound for InstallShield 7.01 and does not generalise**:
different writers disagree, and this disc shows two conventions inside one
image.

## C. The six small files

**P22.** `autorun.inf` is 88 bytes, CRLF-terminated, and names an `open=` or
`shellexecute=` target that is `setup.exe` and not `Installer\Lucignolo.exe`.

**P23.** `autorun.inf` names `Installer\Lucignolo.ico` (or `Lucignolo.ico`) in
an `icon=` line.

**P24.** `Installer.spf` is six bytes and the six bytes are the ASCII word
`codice`. It is **not** a truncated file: it is a one-token configuration
value read by `setup.exe`.

**P25.** The string `codice` appears inside `setup.exe`, and so does the
extension `spf` or the filename `Installer.spf`.

**P26.** `license_it.txt` (54 bytes, three lines ending in the bare word
`GUI`) is a **template stub of a third-party installer front-end**, not a
truncated legal document: the front-end expects `license_<lang>.txt` and
whoever built this disc never replaced the sample.

**P27.** Consequently, `setup.exe` is a **generic, re-usable installer
front-end that is not specific to this game**, and its version resources or
strings will name a product other than *Lucignolo* — a tool name, an author,
or a company that is not the game's developer.

**P28.** `setup.exe` is, like `Lucignolo.exe`, a Borland/Delphi binary: `MZP`
magic, `CODE`/`DATA`/`BSS` section names, and the constant COFF timestamp
`1992-06-19 22:22:17 UTC`.

**P29.** `logo_installer.bmp` is 92 × 314 × 24bpp uncompressed, which at
92 × 314 × 3 = 86,664 bytes plus a 54-byte header is 86,718 — **two bytes
short of the 86,720 on disc**, so there are exactly 2 bytes of row padding
(92 × 3 = 276 is already a multiple of 4, so the two bytes are *not* scanline
padding and are something else: a stray trailing pair, or a 56-byte header).

**P30.** `logo_installer.bmp` is a vertical side banner, i.e. the tall strip
down the left of a wizard dialog, and its content is the *front-end's* artwork
or a Lucignolo-branded replacement — this session predicts **Lucignolo-branded**,
because the file is dated 2007-08-08 and so is the icon.

**P31.** `Lucignolo.ico` is a single 64 × 64 image. The coincidence with
`gf.ico` on the *Grande Fratello* disc being the same non-standard size is
worth one line and no more, and it is a coincidence: two different tools,
four years apart, and 64 × 64 is what you get when someone resizes a bitmap
by hand. **[analogy]**

**P32.** `Lucignolo.ico` and `logo_installer.bmp` share a timestamp date
(2007-08-08) and were produced in the same sitting; their times differ by
about five hours.

## D. `Lucignolo.exe` before it is opened

**P33.** The PE has eight sections named `CODE`, `DATA`, `BSS`, `.idata`,
`.tls`, `.rdata`, `.reloc`, `.rsrc`, ending at 54,272 bytes.

**P34.** The overlay is 1,078,881,568 bytes, i.e. **99.9950 %** of the file
(1 − 54,272 / 1,078,935,840 = 0.99994970…).

**P35.** The `SetupLdrOffsetTable` at 0xC988 begins with the signature
`rDlPtS` and its `Offset0` field is 54,272.

**P36.** Its `Offset1` field — the start of the compressed *file data* as
opposed to the setup header — is greater than 54,272 by less than 300,000
bytes: the setup header (script, file entries, messages) is under 300 KB
compressed.

**P37.** `Lucignolo.exe` imports no DirectX, no OpenGL and no multimedia DLL:
its imports are `kernel32`, `user32`, `gdi32`, `advapi32`, `comctl32`,
`oleaut32`, `ole32`, `shell32` and nothing more exotic. It is an installer.

**P38.** The installer's compression is **LZMA1** (Inno 5.2's default), not
zlib and not bzip2, for the file data.

**P39.** The setup *header* block is compressed with the same LZMA1 stream
format as the data, not with zlib.

**P40.** `SolidCompression` is **off**: each file (or each small run of files)
is its own LZMA stream, which is what makes selective extraction possible and
what a 1 GB installer of mostly-incompressible media would be built with
anyway.

**P41.** The first attempt at LZMA decompression fails because of Inno's
4-byte-CRC-per-4096-byte-chunk framing around the compressed stream, and the
tool written here documents that failure in its source. **[analogy]**

## E. What comes out — the numbers

**P42.** Total uncompressed payload is between 1.10 GB and 1.35 GB, point
estimate **1.21 GB** (1,300,000,000 bytes).

**P43.** The compression ratio is therefore between **1.02× and 1.25×**, point
estimate **1.21×** — far below the 3.3773× that `Data1.cab` achieved on
*Grande Fratello*, and that low ratio is itself the finding: it means the
payload is already-compressed media.

**P44.** The installer contains between 300 and 2,000 files, point estimate
**700**.

**P45.** It contains between 8 and 60 directories, point estimate **25**.

**P46.** The single largest extracted file is over 100,000,000 bytes.

**P47.** The ten largest extracted files together account for over **70 %** of
the extracted bytes.

**P48.** At least 60 % of extracted bytes are video.

**P49.** Fewer than 5 % of extracted bytes are executable code (`.exe`,
`.dll`).

**P50.** There is at least one redistributable runtime *inside* the installer
in addition to the DirectX 9.0c on the disc root — a codec pack, a VC++
runtime, or a media framework.

## F. The engine

**P51.** The game is a 32-bit Windows PE and **not** a Delphi binary: it is
built with Microsoft Visual C++, point estimate **6.0 or 7.1**.

**P52.** The engine is **not** one of the named hobby/commercial adventure
runtimes (Adventure Game Studio, Wintermute, Visionaire, SCUMM-family). No
string identifying one of those appears in the extracted tree.

**P53.** The engine is **not** Macromedia Director and **not** Flash: no
`.dcr`, `.dxr`, `.dir`, `.cst`, `.swf` and no Xtras directory.

**P54.** It is instead an in-house or contracted engine with no public name,
and the strongest identification available will be a toolchain string
(compiler, linker version, a middleware DLL) rather than an engine name.

**P55.** `fmod.dll` — the one DLL shared by all three previous Italian discs,
and the chapter-closing joke of `pc-grandefratello-doc` — is **absent** here.
`discdiff.py` finds **zero** filenames common to all four discs other than
generic runtime names.

**P56.** Audio middleware, if present, is Bass (`bass.dll`) or plain
DirectShow/`winmm`, not FMOD.

**P57.** There is at least one proprietary container/archive format with its
own magic, holding backgrounds or sprites.

**P58.** At least one file group is plain-text and human-readable — dialogue,
room definitions, or hotspot tables — as was true on all three previous discs.

**P59.** The single-byte-XOR experiment (`zob.py`) **fails** here: no image or
data group on this disc is obfuscated by a one-byte XOR. It costs one command
and it is worth running anyway. **[analogy]**

**P60.** Still images are stored as JPEG or PNG rather than as Targa or a
custom raster: 2007, and a disc this size does not need an uncompressed
format.

**P61.** There is a savegame or progress format, and it is written to
`%APPDATA%` or the install directory rather than to the registry.

## G. The content and where it came from

**P62.** Video is present.

**P63.** The container is **AVI** (RIFF), not MPEG program/system stream and
not WMV.

**P64.** The codec is **DivX or XviD** (FourCC `DIVX`, `DX50`, `XVID`), not
Cinepak, not Indeo, not Bink, not Smacker.

**P65.** Frame size is 640 × 480 or smaller, and at most 25 fps.

**P66.** The video is **broadcast material** — footage shot for the television
programme — and not rendered CGI or in-engine capture. Evidence available
without a decoder: interlacing flags, a 25 fps PAL rate, and 4:3 broadcast
dimensions.

**P67.** Unlike *Grande Fratello*, the clips carry **no usable continuous
timecode** across a single source recording, because AVI has no GOP timecode
and this is exactly where the previous disc's method does not transfer. The
provenance argument here has to be rebuilt from container fields instead, and
it will be **weaker**. **[analogy]**

**P68.** Total video runtime across all clips is between 20 and 90 minutes,
point estimate **45 minutes**.

**P69.** That is more than the 11 minutes 53 seconds of programme footage on
the *Grande Fratello* disc.

**P70.** Audio inside the video is MP3-in-AVI, 44.1 kHz stereo.

**P71.** There is separate music, and it is Ogg Vorbis or MP3, not WAV: fewer
than 10 % of audio bytes on this disc are uncompressed PCM.

## H. Attribution

**P72.** The installer names a **developer or publisher** somewhere — a
version resource `CompanyName`, a copyright string, a credits file, or an
`AppPublisher` in the Inno setup header.

**P73.** That name is **not** Trecision and **not** GMM Entertainment: it is a
fourth Italian outfit this collection has not seen.

**P74.** A Mediaset entity — `Mediaset`, `RTI`, `Italia 1`, or a licensing
subsidiary — appears in at least one string in the extracted payload.

**P75.** No such name appears anywhere on the disc **outside** the installer:
publisher, data preparer and copyright fields in the volume are empty, and
the seven files other than `Lucignolo.exe` name nobody. **[analogy]**

**P76.** The installer's `AppVersion` or an internal version string gives a
version number, and it is `1.0` or `1.00`.

**P77.** A release year appears in a copyright string, and it is **2007** —
matching the disc's dates rather than predating them.

## I. The cross-disc comparison

**P78.** The four-disc comparison produces **less** than the three-disc
comparison did. The two Mediaset tie-ins, four years apart, have no shared
file, no shared middleware, no shared installer technology and no shared
structure, and the chapter that tries it will end by saying the comparison
says nothing. **[analogy]**

**P79.** The one structural echo that *does* survive is proportional, not
technical: on both discs the game proper is a minority of the disc. Here the
game-after-DirectX-and-installer-overhead is under **97 %** of the disc — that
is, this disc wastes proportionally *less* than *Grande Fratello* did, because
DirectX 9.0c is 3.15 % of 1.11 GB where DirectX 8.1 was 15.57 % of its disc.

**P80.** `compare.py` remains unused for a third consecutive session.

## J. Process

**P81.** This session's headline finding is inside the installer and not in
the eight-file tree, and the eight-file tree will be one chapter, not four.

**P82.** The extracted tree plus the ISO extraction exceeds 2.5 GB in
`_work/`, and nothing from it is committed.

**P83.** At least one number quoted in the session brief turns out to be
slightly wrong when re-derived, and it is a byte count rather than a date.
