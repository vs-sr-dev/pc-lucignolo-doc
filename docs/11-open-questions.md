# 11 — Open questions

Each one with the measurement that produced it and the attempts that failed,
because an open question without either is a shrug.

---

## 1. Inno's call-instruction filter, unreversed

**The measurement.** `--extract` writes 2,440 files whose sizes and MD5
digests are declared in the installer's own location records. 2,418 match.
Twenty-two do not, and the twenty-two are exactly the entries carrying the
`CallInstructionOptimized` flag, which are exactly the twenty-two PE files:

```
$ python tools/inno.py _work/iso/Installer/Lucignolo.exe --extract _work/game
files written : 2440
MD5 mismatches: 22
```

```
entries with CallInstructionOptimized: 22   (19 with flags 0x0092, 3 with 0x0091)
```

The filter is real and the transformed data is visible. In `ILUT.dll`, the
32-bit operand `0x00001CD2` occurs at five different `E8`/`E9` sites — 1191,
1342, 1506, 1700, 2064. Five calls to five different relative displacements
becoming the same number is exactly what a relative-to-absolute rewrite does,
and it is why the filter improves compression. Independently, `zlib1.dll`
carries a non-zero PE checksum in its optional header and the extracted file
fails it:

```
zlib1.dll   size 55808   stored 0x00017753   computed 0x0000EE42   MISMATCH
```

**What was tried.** Roughly a thousand variants, in five sweeps, each checked
against the stored MD5 of `ILUT.dll` (13,312 bytes, the smallest of the
twenty-two):

- opcode set `E8` only, and `E8`/`E9`, and both plus `0F 80`–`0F 8F`;
- the address base at instruction + 0, 1, 4, 5, and 0–8 exhaustively;
- both signs, `stored − base` and `stored + base`;
- little-endian and big-endian storage of the operand;
- scanning forwards and backwards;
- the scanner advancing by 1 or by 5 after a matched opcode, independently for
  transformed and untransformed sites;
- conditions on the **stored** value: unconditional; high byte `0x00`; high
  byte `0x00` or `0xFF`; value below 16 MB; value inside the file;
- conditions on the **decoded** value: high byte `0x00`; high byte `0x00` or
  `0xFF`; below 16 MB;
- the address base taken as the file offset and as the offset within the solid
  chunk (`chunk_suboffset`, 5,247,054 for this file).

None reproduced the stored digest.

**What that leaves.** The filter is conditional in a way none of the above
captures — most likely it carries a marker that distinguishes a transformed
site from an untransformed byte pattern, and the marker is not in the high
byte in any of the six ways tried. `innoextract` implements it correctly and
was not consulted, on purpose: this repository writes its own readers.

**What it does not affect.** The rewrite touches four-byte operands after
`E8`/`E9` bytes and nothing else. Section headers, import tables, resources,
version blocks and every string are untouched, which is why the timestamps in
[chapter 07](07-three-clocks-and-one-second.md), the imports and strings in
[chapter 06](06-ogre-one-two-four-dagon.md), and the copy-protection strings
in [chapter 04](04-six-bytes-that-say-codice.md) are all sound. Where a claim
would depend on the affected bytes, there is no such claim.

---

## 2. What `CRCEXE` covers

**The measurement.** The offset table declares `CRCEXE = 0xAEA434B7` and
`UncompressedSizeEXE = 681984`, identical in both installers. The
decompression reproduces the size exactly and all 56 framing CRCs pass, so the
decompressed bytes are almost certainly right — but their CRC-32 is
`0x5B0D628A`.

**Tried and rejected:** CRC-32 of the decompressed data; of the unframed
compressed payload; of the raw region including its 9-byte header; of the raw
region after it; Adler-32 of the decompressed data; and CRC-32 with the same
polynomial but no final complement.

**What that leaves.** Inno may compute this field over the *installed*
`setup.e32` after its own transformations, or with a different initial value,
or over a subrange. It is a consistency field on a file this repository never
needed to trust, so it is recorded rather than chased.

---

## 3. The five sectors, still

Inherited from `pc-bloodandlace-doc` and narrowed by `pc-grandefratello-doc`:
three discs end with exactly 155 zero sectors; the P channel of the one real
subchannel dump shows the pause flag high on exactly 150 blocks, which is the
Red Book post-gap; **five sectors remain unexplained.**

This disc was the fourth data point and it points elsewhere. It has no zero
tail, a 121-sector zero run at the *front*, and a trailing region whose size
is fully determined by a 64 KiB buffer round-up
([chapter 02](02-the-sixty-four-kilobyte-echo.md)). Burn4Free is not the
program that wrote the other three, so this is a fourth observation and not a
fourth vote.

The five stay open. This is the third consecutive session to say so, and the
alternative — a theory built to cover four discs written by three different
programs — would be worse than the gap.

---

## 4. Why the first file starts at LBA 150

**The measurement.** Sectors 0–15 are zeros, 16–28 hold the descriptors, path
tables and directory extents, 29–149 are 121 sectors of zeros, and the first
file extent begins at sector 150.

150 sectors is two seconds at 75 sectors per second, which is the Red Book
pre-gap that precedes every track. That is a clean explanation and it is an
inference: nothing in the image says so, `mkisofs` does not do it, and this
session has exactly one Burn4Free image and no way to see whether the number
is a constant, a setting, or a coincidence with a rounding.

Recorded as 121 zero sectors and an unproven reason.

---

## 5. Two months before the release

**External context, labelled as such.** Wikipedia gives *Lucignolo* a
publication date of **30 January 2008**, developed by 7th Sense, published by
2lite, distributed by Halifax.

**The measurement.** The newest file on the disc is `autorun.inf` at
2007-11-29 11:11:56 and the volume was written at 12:36:16 the same day. The
newest file *inside* the installer is `sentence.ssd` at 2007-11-21 23:32:40,
and the installer itself was closed at 2007-11-22 00:26:50.

So every clock on this disc predates the stated release by about two months.
Three readings fit and this repository cannot choose between them:

- the burn is a copy of a gold master or a pre-release/review build, made
  seven weeks before the game reached shops;
- the game was finished in November and published in January, which is an
  entirely ordinary gap, and this is a burn of the finished build;
- the release date is for a re-release, a bundle or a different SKU.

Nothing in the image distinguishes them. There is no build number, no version
resource on the game executable, and no `AppVersion` in either installer
header. What can be said is narrow: **the content of this disc was finished by
22 November 2007.**

---

## 6. Which installer the `Installer\` folder was furnished for

`license_it.txt` (54 bytes, a licence file containing the words *licence
agreement file*, a language, and `GUI`) and `logo_installer.bmp` (92 × 314, a
wizard side banner) are referenced by nothing on the disc — zero hits for
either name across 37 files and 13.4 million printable runs. `license_it.txt`
is dated 16 April 2007, the oldest file on the disc; the bitmap is dated
8 August.

They have the shape of a template pair belonging to an installer front-end
that expects `license_<lang>.txt` and a banner of a fixed height. Inno Setup's
own default wizard image is 164 × 314 — the same height, 72 pixels wider.

What that front-end was, and whether `.spf` is its extension for a package
descriptor, is not answerable from this disc. `Installer.spf` was
[repurposed as the copy protection](04-six-bytes-that-say-codice.md) and its
six bytes say nothing about its format.

---

## 7. The credits

`credits.avi` is 68,803,162 bytes, 2 minutes 17 seconds, Cinepak, and it is
the only place on this disc where a publisher, a distributor or a licensor
could be named — the other 2,439 installed files contain none of
`2lite`, `Halifax`, `Mediaset`, `Italia 1` or `Endemol`.

Reading it means decoding Cinepak and then reading text off decoded frames.
This repository does not decode. The credits are therefore unread, and the
attribution in [chapter 03](03-two-installers-one-of-which-installs-nothing.md)
is stated with that limit attached rather than as an absence.

---

## 8. `MScene006`

Six minigame instruction textures, `MScene001.DDS` to `MScene006.DDS`, are in
`media/materials/textures/MiniGame/Istruzioni`. `gdata` has five `MScene`
directories and `levels.db` names five. `MScene006` occurs in exactly three
places on the disc — twice in `istruzioni.material`, once in
`Istruzioni.overlay` — and nowhere else.

There are six minigames, and three of them run inside ordinary scenes rather
than dedicated `MScene` levels, so the sixth instruction screen has a game to
belong to. Whether the numbering is a leftover from a plan with six `MScene`
levels, or simply an instruction-screen index that never matched the scene
index, is not decidable from the files.

---

## 9. The five referenced paths that are not on the disc

`camera.ogg`, `Footsteps.wav`, `mail.sgi`, `phonebook.sgi`, `web.sgi` — named
by the executable, absent from the payload
([chapter 09](09-one-thousand-three-hundred-and-eighty-seven-sentences.md)).

Three of them are PDA panels and the game has a `showPDA` verb used nine
times. Whether the code paths that name them are reachable, whether the game
handles their absence, and whether a player would ever notice are all runtime
questions. This repository reads a stopped disc and can only say that the
paths are named and the files are not there.

---

## 10. Whether Burn4Free's echo is a general property

[Chapter 02](02-the-sixty-four-kilobyte-echo.md) establishes the mechanism on
this image beyond argument: eight files out of eight, the equality bounded
exactly by the sector padding, and an image length that is an exact multiple
of the buffer size.

Whether Burn4Free always does this, in every version, at every buffer size, or
whether 65,536 is a setting, cannot be answered with one image. A second
Burn4Free image would settle it in one command — `padecho.py` takes the
distance as an argument for exactly that reason.
