# 13 — Tools

Every figure in this repository comes from a command in `tools/`. All of them
use the Python standard library and nothing else; there is no dependency to
install and no binary to trust. They read; two of them write files, both into
a directory you name, and neither of those directories is committed.

Run everything from the repository root with the image beside it.

## Written for this disc

| tool | what it measures |
|---|---|
| **`inno.py`** | Inno Setup 5.2.1: the loader offset table, the two compressed blocks, the setup header, the `TSetupFileEntry` and `TSetupFileLocationEntry` arrays, and single-pass extraction of a solid LZMA chunk. It is the session. |
| **`padecho.py`** | the bytes between each file's end and its sector boundary, and whether they are a copy of the data 65,536 earlier. Takes the distance as an argument so a second Burn4Free image could test it. |
| **`clocks.py`** | the three clocks — the ISO's, Inno's, and the PE COFF header's — and the subtraction that settles the time zone. |
| **`accounting.py`** | the headline proportions, over all three of this disc's sizes: the image, the install, and the expanded tree. Every percentage in the documents comes from here. |
| **`gamestats.py`** | the game's own data: dialogue, voice coverage, the sequence language, actors, scenes, duplicate audio, and a magic-against-extension check on every image including the ones inside the archives. |
| **`avibytes.py`** | how many of an AVI's bytes are picture and how many are uncompressed sound. |
| **`stock.py`** | how much of `media/` is OGRE SDK sample content, with the definition written into the tool rather than into the prose. |
| **`refcheck.py`** | which paths named inside the executable are actually on the disc, resolved case-insensitively. |
| **`bmp.py`** | a Windows bitmap header, with the row-stride arithmetic checked against the file size. Written because `logo_installer.bmp` misses by two bytes in two places at once. |
| **`rsrc.py`** | a PE resource directory, totalled by type. Written to say what differs between `OgrePlatform.dll` and `OgrePlatform.dll.backup`, which is one bitmap and two dialog templates. |

### `inno.py`

```
python tools/inno.py FILE --ldr             # the 44-byte offset table, with an
                                            # accounting that must close on the file size
python tools/inno.py FILE --blocks          # the header block and the engine block
python tools/inno.py FILE --check-lzma      # FORMAT_ALONE against FORMAT_RAW
python tools/inno.py FILE --strings [--min N]
python tools/inno.py FILE --verify-entries  # the self-consistency checks
python tools/inno.py FILE --flags           # the data-entry flag census
python tools/inno.py FILE --files           # name, size, source timestamp
python tools/inno.py FILE --census          # by directory and by extension
python tools/inno.py FILE --extract OUTDIR [--only PREFIX]
```

Three mistakes are recorded in its docstring because they cost time and would
cost it again: the offset table has eight fields and not seven; the compressed
stream is CRC-framed every 4,096 bytes and must be unframed first; and
`FORMAT_ALONE` needs thirteen header bytes where Inno stores five.

`--extract` **reports its checksum failures rather than hiding them**. On this
disc it writes 2,440 files and reports 22 MD5 mismatches, which are exactly
the 22 entries carrying `CallInstructionOptimized` — a filter this session did
not reverse ([open questions](11-open-questions.md)). The equality of those
two counts is the evidence that nothing else is wrong.

## Carried over, and applied

From `pc-grandefratello-doc/tools/`, which was the most complete set this
collection had.

| tool | used for |
|---|---|
| `iso9660.py` | descriptors, both namespaces, the path tables, conformance, dates, gaps, extraction — [01](01-a-disc-that-names-its-burner-and-nobody-else.md) |
| `pe.py` | both installers, the game binary, the twenty-two middleware DLLs — [03](03-two-installers-one-of-which-installs-nothing.md), [06](06-ogre-one-two-four-dagon.md) |
| `strdump.py` | the game's strings, including the copy-protection block — [04](04-six-bytes-that-say-codice.md) |
| `hunt.py` | token searches across 37 files and 13.4 million printable runs, which is what makes "zero hits" a measurement |
| `dates.py` | the nine distinct seven-byte date values, with the misreadings eliminated one at a time |
| `timeline.py` | 35 dated events in one ordered list, which is how the twenty-minute OGRE build was found |
| `discdiff.py` | four discs, by hash and by name — [10](10-four-italian-discs-and-nothing-at-all.md) |
| `census.py` | the extracted tree by extension, with per-extension entropy |
| `audio.py` | 1,215 Ogg files, 102 min 29.31 s |
| `avi.py` | brought forward from `pc-bloodandlace-doc`; eight clips, Cinepak, 512 × 512 |
| `tga.py` | one file: `TaharezLook.tga`, 256 × 256, RLE true colour — CEGUI's skin sheet, and the only Targa on the disc |
| `zob.py` | the single-byte-XOR experiment. **It found nothing, and that is the result**: no image on this disc is obfuscated. One command, and it is the difference between "there is none" and "we did not look". |

## Carried over, and not applicable

A tool that does not apply has not returned zero. It has not been asked a
question. These are listed separately for that reason, and none of them was
run to fill a row.

| tool | why not |
|---|---|
| `rawsect.py` | the image is 544,320 sectors of exactly 2,048 bytes. There is no sync pattern, no header, no EDC and no ECC to read. |
| `ccd.py` | there is no CloneCD control file, no `.img` and no table of contents. |
| `subch.py` | there is no subchannel. This is the capability the session lost relative to the previous disc, and it is why the five sectors could not be pursued here — see [01](01-a-disc-that-names-its-burner-and-nobody-else.md) and [11](11-open-questions.md). |
| `msi.py` | there is no Windows Installer database on this disc. The installer is Inno Setup. |
| `cast.py` | it recovers a character table out of a literal pool compiled into an executable. Here the cast is `characters.ssd`, which is XML, and `gamestats.py --actors` reads it in three lines. |
| `mpeg1.py` | there is no MPEG on this disc. The video is Cinepak in AVI, which is why the previous disc's GOP-time-code method does not transfer — [08](08-six-minutes-of-cinepak.md). |
| `compare.py` | it compares an image against the pressed disc it was made from. **There is no pressed disc.** This is the third consecutive session in which this tool has had nothing to do, and it stays in the repository because the day one of these discs turns up in a drawer it is the first thing to run. |
| `cab.py` | applicable, but out of scope. There is exactly one valid cabinet on this disc, at offset 60,028 inside `directx_9c_redist.exe`: `MSCF`, version 1.3, one folder, nine files, `cbCabinet` 35,024,765. It is Microsoft's DirectX 9.0c payload and not this game's content, so it was identified and left closed. The other two `MSCF` occurrences in that file fail every header check and are strings in the extractor's code. |

## Reproducing everything

```
# the image, the volume, the padding
python tools/iso9660.py "Lucignolo Il Videogioco.iso" --vd
python tools/iso9660.py "Lucignolo Il Videogioco.iso" --tree --joliet
python tools/iso9660.py "Lucignolo Il Videogioco.iso" --conform
python tools/iso9660.py "Lucignolo Il Videogioco.iso" --gaps
python tools/iso9660.py "Lucignolo Il Videogioco.iso" --dates
python tools/padecho.py "Lucignolo Il Videogioco.iso"
python tools/iso9660.py "Lucignolo Il Videogioco.iso" --extract _work/iso --joliet

# the two installers
python tools/pe.py _work/iso/setup.exe
python tools/inno.py _work/iso/setup.exe --ldr
python tools/inno.py _work/iso/setup.exe --blocks
python tools/inno.py _work/iso/setup.exe --strings --min 2
python tools/inno.py _work/iso/setup.exe --verify-entries
python tools/inno.py _work/iso/Installer/Lucignolo.exe --ldr
python tools/inno.py _work/iso/Installer/Lucignolo.exe --verify-entries
python tools/inno.py _work/iso/Installer/Lucignolo.exe --flags
python tools/inno.py _work/iso/Installer/Lucignolo.exe --census
python tools/inno.py _work/iso/Installer/Lucignolo.exe --extract _work/game

# the game
python tools/pe.py _work/game/bin/release/Lucignolo.exe
python tools/strdump.py _work/game/bin/release/Lucignolo.exe --min 6
python tools/refcheck.py notes/strings-game.txt _work/game/bin/release
python tools/gamestats.py _work/game --all
python tools/stock.py _work/game/media
python tools/audio.py _work/game/media/Sound --ogg
python tools/avi.py _work/game/media/video --summary
python tools/avibytes.py _work/game/media/video
python tools/zob.py _work/game/media --scan
python tools/bmp.py _work/iso/Installer/logo_installer.bmp
python tools/rsrc.py _work/game/bin/release/OgrePlatform.dll \n                     _work/game/bin/release/OgrePlatform.dll.backup

# the clocks, the totals, the other discs
python tools/clocks.py "Lucignolo Il Videogioco.iso" \
    _work/iso/Installer/Lucignolo.exe _work/game/bin/release/Lucignolo.exe
python tools/timeline.py --iso "Lucignolo Il Videogioco.iso" \
    --pe-dir _work/game/bin/release _work/iso
python tools/accounting.py "Lucignolo Il Videogioco.iso" _work/iso _work/game
python tools/discdiff.py \
    ../pc-zerocomico-doc/_work/iso ../pc-bloodandlace-doc/_work/iso \
    ../pc-grandefratello-doc/_work/cab _work/game
```

The saved output of every one of those is in [`notes/`](../notes/). `_work/`
reaches 2.53 GB and is not committed; neither is the image.
