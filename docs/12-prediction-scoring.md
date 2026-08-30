# 12 — Prediction scoring

[The predictions](00-predictions.md) were written before the image was opened
and have not been edited since. Eighty-three clauses.

| | |
|---|---|
| **hit** | **45** |
| **mixed** | **13** |
| **miss** | **25** |

For continuity: *Blood & Lace* scored 45 of 70, *Grande Fratello* 40 of 76,
this disc 45 of 83. The hit rate is 54.2 %, against 52.6 % and 64.3 %.

The number is not the interesting part. Twenty of the twenty-five misses come
from two sections, and ten of them come from **one wrong belief**, which is
the same failure mode `pc-grandefratello-doc` recorded when nine of its
thirty-six errors turned out to be a single discovery.

---

## The one wrong belief

Sections E and G of the predictions — *what comes out* and *the content* —
were written on the assumption that a 1.11 GB television tie-in is a disc full
of television. That assumption is stated explicitly in P43: *"that low ratio
is itself the finding: it means the payload is already-compressed media"*, and
in P48: *"at least 60 % of extracted bytes are video"*.

It is wrong, and it is wrong in a consistent direction. Everything downstream
of it failed:

| | predicted | measured |
|---|---|---|
| P42 payload | 1.10–1.35 GB, point 1.21 | **1,411,108,085** — above the range |
| P43 ratio | 1.02–1.25×, point 1.21 | **1.3083×** — above the range |
| P44 files | 300–2,000, point 700 | **2,440** |
| P45 directories | 8–60, point 25 | **97** |
| P46 largest file | over 100,000,000 | **68,803,162** |
| P47 top ten | over 70 % of bytes | **26.528 %** |
| P48 video share | ≥ 60 % of bytes | **20.945 %** of the install |
| P64 codec | DivX or XviD, **not Cinepak** | **Cinepak** |
| P68 runtime | 20–90 min, point 45 | **6 min 37.5 s** |
| P69 vs Grande Fratello | more than 11 min 53 s | **56 % of it** |

Ten misses, one cause. The disc is not a video disc: it is a **texture** disc.
1,153 DDS files are 51.028 % of the expanded tree, and the video is 13.841 %.
The shape that was predicted — a handful of enormous media files with the game
as a rounding error — is the *Grande Fratello* shape, and the instruction not
to write "as on Grande Fratello" was obeyed at the level of wording and
disobeyed at the level of the model underneath it.

That is worth saying precisely, because it is a better lesson than the score.
**The trap was not the sentence, it was the prior.** A prediction that never
mentions the previous disc can still be entirely inherited from it, and the
only defence is to ask what a *different* answer would look like — here, "what
if a gigabyte means textures?" — before committing the numbers.

---

## Where the analogies worked, and the one that was not labelled

Nine clauses were marked **[analogy]**, meaning they were explicitly reaching
for a previous disc. They scored **seven hits, two mixed, no misses** —
P11, P14, P31, P41, P59, P67, P78 hit; P75 and P79 mixed.

Look at what those nine are about: the five unexplained sectors, the census
artefact from the `.`/`..` records, the 64 × 64 icon coincidence, the LZMA
framing failure, the XOR experiment, the weakness of the provenance argument,
the emptiness of the cross-disc comparison. Every one is a claim about
**method or process**, and every one held.

The analogies that failed were about **content** — P68 and P69, the video
runtime against *Grande Fratello*'s 11 min 53 s — and **P69 was not marked
`[analogy]` at all**, even though it names the previous disc's figure in its
own text. The labelling scheme missed the one case it most needed to catch.

The rule that falls out: an analogy to a previous disc is reliable about *how
to measure* and unreliable about *what will be measured*. Carry the tools,
not the answers.

---

## The misses worth reading individually

**P20 — the timezone, right shape and wrong side.** Predicted: Inno stores
its source timestamps in UTC, one hour behind the ISO records. Measured: Inno
stores them in **local** time, with a flag that says so, and zero of 2,440
entries set it. The prediction correctly anticipated a one-hour relationship
between two clocks and put it between the wrong pair — the actual hour is
between Inno's local timestamp and the PE COFF header's UTC one, and it is
59 minutes 59 seconds rather than 60. This is the good way to be wrong: the
shape was right, and the shape is what made the measurement worth taking.

**P27 — `setup.exe` as a generic front-end.** Predicted: a re-usable
third-party installer front-end naming a company that is not the developer.
Measured: an Inno Setup installer with `CompanyName: 7thsense` and
`FileDescription: Lucignolo Setup`, built for this game and no other. The
prediction was reasoning from `license_it.txt` and `logo_installer.bmp`, which
*do* look like a third-party front-end's templates — and it turns out
[they are orphans](03-two-installers-one-of-which-installs-nothing.md)
belonging to no program on the disc. Right clue, wrong conclusion drawn from
it.

**P25 — where `codice` would be.** Predicted: the string `codice` appears
inside `setup.exe`. Measured: it appears inside the **game's** executable, as
the constant in a disc check. The prediction had the right idea — that the
six bytes are compared against something — and looked in the wrong binary,
because it assumed a six-byte file next to an installer was an installer's
business.

**P40 — solid compression.** Predicted off, reasoning that a 1 GB installer of
mostly-incompressible media would not bother. Measured: one solid chunk,
1,078,552,497 bytes, all 2,440 files. This mattered practically: it is why
extraction had to be a single streaming pass.

**P54 — the engine has no public name.** Predicted an in-house or contracted
engine identifiable only from toolchain strings. Measured: **OGRE 1.2.4
"Dagon"**, named in a log file the developers shipped by accident. The
prediction reasoned that a small Italian studio in 2007 would not have a named
engine; it did not consider that the named engine would be free.

**P57 — a proprietary container.** Predicted at least one format with its own
magic holding backgrounds or sprites. Measured: **none**. The containers are
ordinary ZIP archives that OGRE reads natively, and the private extensions
(`.sgi`, `.ssd`, `.osm`) are XML or a public exporter's format. This disc has
no format to reverse, which is the first time that has been true in this
collection.

**P74, P76, P77 — attribution.** Predicted that a Mediaset entity would appear
in a string, that a version number would be found and be `1.0`, and that a
copyright string would give the year 2007. All three are **absent**: no
broadcaster, no publisher, no distributor, no version, no copyright, anywhere
in 2,440 files. The only unread surface is `credits.avi`, which is stated as a
limit in [chapter 11](11-open-questions.md). Three misses that together make a
finding: this product's files name nobody but the people who wrote them.

**P83 — the brief.** Predicted that at least one figure quoted in the session
brief would turn out slightly wrong when re-derived, and that it would be a
byte count. Every figure in the brief re-derived exactly: 96.79 %, the
1,078,881,568-byte overlay at 99.995 %, 544,319 sectors, 124 unclaimed in four
runs, 121 zeros at 29–149, 8 files and 1,114,445,972 bytes, 92 × 314, 64 × 64,
`%/@`, `rDlPtS` at 0xC988, and 54,272. Nothing was off. A miss, and a
creditable one to lose.

---

## The clauses that hit and were not obvious

**P08** — that the sector past the declared volume would be stale buffer
content whose bytes appear inside one of the three files at the end of the
image. It is 100 % of its bytes, from `setup.exe`, 65,536 earlier. The
prediction reached the mechanism without the distance.

**P41** — that the first LZMA attempt would fail on Inno's chunk framing and
that the tool would document why. Both happened, and the failure was more
useful than the success: the error position being a multiple of 4,096 is what
identified the framing.

**P59** — that the XOR experiment would fail. It costs one command and it was
worth running to be able to say *1,609 images, 1,609 correct magic numbers,
zero exceptions* instead of *we did not look*.

**P29** — the two-byte discrepancy in the bitmap. Predicted 86,718 against
86,720 and said the two bytes were not scanline padding. They are two trailing
zeros, and the header's `biSizeImage` field over-declares by exactly the same
two.

**P18** — that a third clock inside the installer or an executable would break
the timezone tie. It did, to the second, and it produced the strongest chapter
in the repository.

---

## Full table

| | verdict | note |
|---|---|---|
| P01 cooked ISO, no subchannel layer, regression stated | hit | page one of [01](01-a-disc-that-names-its-burner-and-nobody-else.md) |
| P02 three descriptors at 16/17/18 | hit | |
| P03 `%/@` is UCS-2 Level 1 | hit | |
| P04 nothing observable changes; both trees hold the same eight files | mixed | true as written, but the two namespaces do not agree on names |
| P05 at least two names differ between the trees | mixed | six differ; the reason is a 13-character truncation, not 8.3 |
| P06 `;1` version suffixes | hit | |
| P07 volume space size 544,319 | hit | |
| P08 sector 544,319 is stale buffer, bytes found in an end-of-image file | hit | 100 % of them, from `setup.exe` |
| P09 121 zeros because the first extent is at LBA 150, the Red Book pre-gap | mixed | LBA 150 confirmed; the reason stays [an inference](11-open-questions.md) |
| P10 no 155-sector zero tail | hit | |
| P11 the five stay unexplained, no four-point theory | hit | **[analogy]** |
| P12 root record date all zero in the primary | hit | |
| P13 all zero in the supplementary too | hit | |
| P14 the `.`/`..` records are two of the 124 | hit | **[analogy]** |
| P15 124 unclaimed in four runs, no inter-file gaps | hit | |
| P16 PVD tz 0, directory records tz 4 | hit | |
| P17 the directory records are right; the dates are Italian local | hit | |
| P18 a third clock breaks the tie in favour of local | hit | the PE COFF header, by 59 min 59 s |
| P19 the installer holds comparable internal timestamps | hit | 2,440 of them |
| P20 Inno stores them in UTC, one hour behind | **miss** | local, flagged; see above |
| P21 the InstallShield inference does not generalise | hit | [07](07-three-clocks-and-one-second.md) |
| P22 `autorun.inf` opens `setup.exe` | hit | |
| P23 and names `Lucignolo.ico` | hit | |
| P24 `Installer.spf` is six bytes `codice`, not truncated, read by `setup.exe` | mixed | read by the **game**, and it is copy protection, not configuration |
| P25 `codice` and `spf` appear inside `setup.exe` | **miss** | `codice` is in the game binary; `spf` only in DirectX noise |
| P26 `license_it.txt` is a template stub, not a truncated document | mixed | template shape confirmed; "third-party front-end" unproven |
| P27 `setup.exe` is a generic front-end naming someone else | **miss** | purpose-built, names `7thsense` |
| P28 `setup.exe` is Delphi, `MZP`, COFF 1992-06-19 | hit | |
| P29 the bitmap is two bytes over 86,718 and it is not scanline padding | hit | |
| P30 a vertical wizard banner, Lucignolo-branded | mixed | dimensions confirm the shape; the artwork was not examined |
| P31 the icon is one 64 × 64 image; the `gf.ico` echo is a coincidence | hit | **[analogy]** |
| P32 icon and bitmap share a date, about five hours apart | hit | 14:01:34 and 19:19:40 |
| P33 eight sections ending at 54,272 | hit | |
| P34 overlay is 1,078,881,568, 99.9950 % | hit | |
| P35 the table at 0xC988 starts `rDlPtS`, `Offset0` is 54,272 | mixed | the table is right; 54,272 is `Offset1`, not `Offset0` |
| P36 the compressed setup header is under 300 KB | mixed | 99,977 bytes — but the clause described the wrong field |
| P37 the loader imports only the ordinary Win32 DLLs | mixed | five DLLs, none exotic, but not the list given |
| P38 LZMA1, not zlib or bzip2 | hit | |
| P39 the header block uses the same LZMA1 framing | hit | |
| P40 `SolidCompression` off | **miss** | one solid chunk of 2,440 files |
| P41 the first LZMA attempt fails on the framing, documented in the tool | hit | **[analogy]** |
| P42 payload 1.10–1.35 GB | **miss** | 1.41 GB |
| P43 ratio 1.02–1.25× | **miss** | 1.3083× |
| P44 300–2,000 files | **miss** | 2,440 |
| P45 8–60 directories | **miss** | 97 |
| P46 largest file over 100 MB | **miss** | 68,803,162 |
| P47 top ten over 70 % of bytes | **miss** | 26.528 % |
| P48 at least 60 % of bytes are video | **miss** | 20.945 % |
| P49 under 5 % of bytes are executable code | hit | 0.817 % |
| P50 a second redistributable runtime inside the installer | **miss** | none; and the game's own MSVC runtime is not shipped either |
| P51 32-bit MSVC, 6.0 or 7.1 | hit | linker 7.10 |
| P52 not AGS, Wintermute, Visionaire or SCUMM | hit | |
| P53 not Director or Flash | hit | |
| P54 an unnamed in-house engine | **miss** | OGRE 1.2.4 "Dagon" |
| P55 `fmod.dll` absent; nothing common to all four discs | hit | zero, full stop |
| P56 audio is Bass or DirectShow, not FMOD | mixed | not FMOD; it is Audiere |
| P57 at least one proprietary container with its own magic | **miss** | none exists |
| P58 at least one plain-text, human-readable file group | hit | all of the logic |
| P59 the XOR experiment fails | hit | **[analogy]**; 1,609 images, zero exceptions |
| P60 stills are JPEG or PNG rather than Targa or custom | **miss** | DDS, 1,453 of 1,609 |
| P61 saves go to `%APPDATA%` or the install directory, not the registry | hit | `{app}\media\Save\` |
| P62 video is present | hit | |
| P63 the container is AVI | hit | |
| P64 DivX or XviD, not Cinepak | **miss** | Cinepak |
| P65 640 × 480 or smaller, at most 25 fps | hit | 512 × 512, 15 fps |
| P66 broadcast material, shown by interlacing, 25 fps and 4:3 | **miss** | none of the three survives the resampling |
| P67 no usable timecode; the provenance argument is weaker | hit | **[analogy]** |
| P68 20–90 minutes of video | **miss** | 6 min 37.5 s |
| P69 more than Grande Fratello's 11 min 53 s | **miss** | 56 % of it — and this should have been marked **[analogy]** |
| P70 MP3-in-AVI at 44.1 kHz | **miss** | PCM at 48 and 32 kHz |
| P71 music is Ogg or MP3; under 10 % of audio bytes are PCM | mixed | music is Ogg; PCM is 42.2 % of all audio bytes |
| P72 the installer names a developer or publisher | hit | `7thsense` |
| P73 not Trecision, not GMM — a fourth outfit | hit | 7Th Sense s.r.l. |
| P74 a Mediaset entity appears in a string | **miss** | zero hits in 2,440 files |
| P75 no name outside the big installer; publisher and preparer blank | mixed | blank fields confirmed; the name is in `setup.exe` too |
| P76 a version string, and it is 1.0 | **miss** | no version string anywhere |
| P77 a copyright year, and it is 2007 | **miss** | no copyright string anywhere |
| P78 the four-disc comparison produces less than the three-disc one | hit | **[analogy]** |
| P79 the structural echo is proportional; under 97 % of the disc | mixed | 96.7857 % is right; "the game is a minority of the disc" is not |
| P80 `compare.py` unused for a third session | hit | |
| P81 the headline is inside the installer; the tree is one chapter | **miss** | the tree is three chapters and holds the echo and the protection |
| P82 `_work/` exceeds 2.5 GB; nothing committed | hit | 2.53 GB |
| P83 a figure in the brief is slightly wrong, and it is a byte count | **miss** | every figure in the brief re-derived exactly |
