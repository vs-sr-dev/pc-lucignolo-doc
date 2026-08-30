# 05 — Opening a gigabyte

Until this chapter, this repository had documented a burn. `Installer\Lucignolo.exe`
is 1,078,935,840 bytes — **96.7857 %** of the disc — and everything that makes
this a game rather than a file is inside it.

## Getting it open, including the two ways that did not work

`inno.py` is written for this file and reads it with the standard library
only: `lzma`, `zlib`, `bz2`, `struct`, `binascii`. Inno Setup's three
compression choices are all in Python's standard library, so there is no
dependency to install and nothing to trust.

Three things had to be got right, and two of them were got wrong first. They
are in the tool's docstring as well as here, because a tool that only records
its final state is a tool that has to be re-debugged by the next person.

**The offset table was read one field short.** The 12-byte identifier
`rDlPtS` + `CD E6 D7 7B 0B 2A` is followed by *eight* 32-bit fields, not
seven: there is a `Version` field, value 1, between the identifier and
`TotalSize`. Mapping seven fields onto those 32 bytes put `Offset0` at
0xAEA434B7 — 2.9 GB into a 1.07 GB file — and the tell was not that number.
The tell was that the mis-read `CRCEXE` came out as **681,984**, which is far
too round for a checksum, and which is in fact the uncompressed size of the
Inno engine. **A CRC that looks like a size means the window has slipped**,
and that is a more reliable alarm than an offset that is obviously wrong,
because an offset that is obviously wrong might just be a big file.

**`lzma.FORMAT_ALONE` was fed the framed stream.** Inno's compressed blocks
are not a plain LZMA stream: they carry a CRC-32 before every 4,096 bytes of
compressed data. Handing the region straight to the decompressor decodes the
first chunk and then throws `Corrupt input data` at a position that is always
a multiple of 4,096 plus a few bytes, which is the diagnostic. The frame has
to be stripped first.

**`FORMAT_ALONE` wants a 13-byte header and Inno stores 5.** Inno writes the
LZMA1 properties byte and the dictionary size and stops; there is no
uncompressed-size field. Prepending eight `0xFF` bytes — the `.lzma`
convention for *size unknown* — makes `FORMAT_ALONE` accept it. The
alternative, `FORMAT_RAW` with the properties byte unpacked by hand into
lc/lp/pb, is implemented too, and `--check-lzma` runs both and compares,
because a decompressor that agrees with a second independent route is worth
more than one that merely returns bytes.

The block framing, once known, is short enough to state completely:

```
uint32  CRC-32 of the next five bytes
uint32  stored_size, the framed size including the per-chunk CRCs
uint8   compressed: 1 = LZMA1, 0 = stored
then, repeating:
uint32  CRC-32 of the chunk
bytes   up to 4096 bytes of chunk
```

and a block at `Offset0` is preceded by a 64-byte NUL-padded identification
string, which is how this file dates itself:

```
$ python tools/inno.py _work/iso/Installer/Lucignolo.exe --blocks
=== setup header at 1078606773 ===
  identification    : b'Inno Setup Setup Data (5.2.1)'  (padding all NUL: True)
  header CRC        : 0xBC190AD9 computed 0xBC190AD9  OK
  stored_size       : 41128 (framed)
  compressed flag   : 1  (LZMA1)
  chunks of 4096    : 11, 0 with a bad CRC
  LZMA1 properties  : 0x5D  lc=3 lp=0 pb=2 dict=2097152
  decompressed      : 410756 bytes
```

## Two blocks, not one

The region between `Offset0` and `OffsetEXE` is 99,977 bytes. The header block
accounts for 41,201 of them. The remaining 58,776 are a **second** compressed
block, immediately after the first, ending exactly at `OffsetEXE`, and it
holds the file location records.

That second block decompresses to **170,800 bytes**, and this is where the
file dates itself a second time. A `TSetupFileLocationEntry` is a fixed-size
record and its size depends on which digest the version uses. Of the plausible
strides only **70** divides 170,800 without remainder — 2,440 times. The
20-byte SHA-1 variant that Inno adopted at 5.3.9 would make the record 74
bytes, and 74 does not divide 170,800. So the digest here is MD5, the version
is below 5.3.9, and the identification string that says 5.2.1 is corroborated
by arithmetic rather than believed.

## The file entry layout, derived rather than recalled

The `TSetupFileEntry` array was not found by knowing where it starts. It was
found by measuring: `--strings` walks the header block as length-prefixed
strings and prints the offset of each, and the gaps between consecutive
destination names, minus the name lengths, come out at a **constant 79** for
every pair. That fixes the record as 79 bytes plus its three name lengths, and
the layout that fills 79 bytes is the one in the tool's comment block.

The confirmation is independent of the derivation. Each record carries a
`LocationEntry` index, and on an installer whose files were compiled in order
that index must read 0, 1, 2, 3 … — and does:

```
$ python tools/inno.py _work/iso/Installer/Lucignolo.exe --verify-entries
header block            : 410756 bytes
file entry array starts : 22973
file entry array ends   : 321085
file entries            : 2440
data entries            : 2440
locations are 0..N-1    : True
every location in range : True
data entries unreferenced: 0
fixed part of the record: [79]
distinct chunks         : 1
   start_offset            0  compressed   1078552497  2440 files
sum of OriginalSize     : 1411108085
```

2,440 file entries and 2,440 data entries; the locations are a permutation of
0..2439 with nothing unreferenced; the fixed part of the record is 79 for all
2,440 of them. `find_file_entries` locates the array by requiring twenty
consecutive records to parse with consecutive location indices and a
destination beginning with a brace, and nothing else in the 410,756-byte block
satisfies that.

## One solid chunk

```
distinct chunks         : 1
   start_offset            0  compressed   1078552497  2440 files
```

`SolidCompression` is **on**. All 2,440 files are one LZMA stream, introduced
by the `zlb\x1a` magic at `Offset1`:

```
Lucignolo Offset1  @  54272  b'zlb\x1a]\x00\x00\x80\x00\x00&\x96\x8ep...'
```

`zlb\x1a`, then the properties byte `0x5D` (lc=3, lp=0, pb=2) and a dictionary
size of `0x00800000` — 8 MiB, four times the 2 MiB the header blocks use.
1,078,552,497 compressed bytes plus the four bytes of magic is 1,078,552,501,
which is exactly the size of the file-data area. The accounting closes again.

Solid compression is why extraction has to be a single streaming pass. The
files' `ChunkSuboffset` values are increasing, so `--extract` decompresses
incrementally and writes each file as its byte range goes past, discarding
what it has already used. A 1.4 GB payload costs a few megabytes of memory.

```
$ python tools/inno.py _work/iso/Installer/Lucignolo.exe --extract _work/game
files written : 2440
MD5 mismatches: 22
```

```
$ python -c "
import os
t=n=0
for r,d,fs in os.walk('_work/game'):
    for f in fs: t+=os.path.getsize(os.path.join(r,f)); n+=1
print(n, t)"
2440 1411108085
```

2,440 files, 1,411,108,085 bytes, matching the sum of `OriginalSize` from the
header to the byte.

## The twenty-two that fail their checksum, and why that is the good news

```
MD5 mismatches: 22
   {app}\bin\release\audiere.dll
   {app}\bin\release\CEGUIBase.dll
   ... 19 more ...
   {app}\bin\release\OgreMain.dll
```

Every mismatch is an executable. And the set is not approximately the
executables, it is **exactly** the set of entries carrying one flag:

```
$ python tools/inno.py _work/iso/Installer/Lucignolo.exe --flags
data entries : 2440
  0x0082  x2418   VersionInfoNotValid, ChunkCompressed
  0x0092  x19     VersionInfoNotValid, CallInstructionOptimized, ChunkCompressed
  0x0091  x3      VersionInfoValid, CallInstructionOptimized, ChunkCompressed

  CallInstructionOptimized         22 of 2440
```

Inno applies a filter to PE files before compressing them, rewriting the
four-byte operands of `CALL`/`JMP` instructions so that calls to the same
target become the same number and compress better. The stored MD5 is of the
*original* file, so a reader that does not reverse the filter gets 22
mismatches and no others. This session did not manage to reverse it —
[open questions](11-open-questions.md) records what was tried and what the
evidence is — but the important part is that **the checksum found the bug**.
The tool reports the mismatch rather than swallowing it, and 22 = 22 is a
tighter correspondence than any argument.

The corruption is confined to four-byte operands after `E8`/`E9` bytes inside
those 22 files. It does not touch strings, import tables, section headers or
resources, so every use those files are put to in the chapters that follow —
strings, imports, timestamps, sizes — is unaffected. Where it would matter, it
is flagged.

## What came out

```
$ python tools/inno.py _work/iso/Installer/Lucignolo.exe --census
files                   : 2440
total uncompressed bytes: 1411108085

=== by top-level directory ===
                                     files          bytes  % bytes
{app}\gdata                            148      786513041  55.737%
{app}\media                           2263      612672400  43.418%
{app}\bin                               29       11922644   0.845%

=== by extension ===
.zip                                    55      732994337  51.945%
.avi                                     8      295563076  20.945%
.dds                                   300      105655464   7.487%
.ogg                                  1215       89194854   6.321%
.mesh                                  119       61866810   4.384%
.osm                                    48       55296596   3.919%
.skeleton                              115       49454575   3.505%
.dll                                    20       11027968   0.782%
.png                                    75        6286804   0.446%
```

Three directories. `bin` is the program and its middleware, 29 files and
**0.845 %** of what gets installed. `gdata` is the forty-eight scenes. `media`
is everything else.

## The compression ratio, and what it says

```
$ python tools/accounting.py "Lucignolo Il Videogioco.iso" _work/iso _work/game
installer payload compressed       1078552501
bytes written                      1411108085
compression ratio                      1.3083x
```

**1.3083×.** *Grande Fratello*'s `Data1.cab` managed 3.3773×. The difference
is not that Inno is worse than Microsoft's cabinet; it is that 51.945 % of
what this installer carries is already-compressed ZIP archives and 20.945 % is
already-compressed video, and LZMA cannot compress those twice.

Which raises the number that the census above conceals. Those 55 `.zip` files
are not archives the installer happens to carry — they are OGRE resource
archives that the engine reads directly, and the tree the game actually works
in is the tree with them opened:

```
=== the expanded tree ===
resource archives                          55
their size as files                 732994337   51.945 % of the install
members inside them                      2991
their uncompressed size            1457247171
archive ratio                          1.9881x
EXPANDED TREE                      2135360919
expansion over the image               1.9155x
```

**2,135,360,919 bytes.** A 1.11 GB disc that becomes a 1.41 GB installation
that reads a 2.14 GB tree — 1.9155× the image, through two independent layers
of compression stacked on top of each other, LZMA over Deflate.

And in that 2.14 GB tree:

```
=== what the expanded tree is made of ===
DDS textures inside archives       1089630304   51.028 % of the expanded tree
   as a count                            1153
video                               295563076   13.841 % of the expanded tree
Ogg Vorbis audio                     89194854   4.177 % of the expanded tree
the game executable                    492032   0.02304 % of the expanded tree
everything in bin/                   11922644   0.558 % of the expanded tree
```

**Half of it is texture.** 1,153 DDS files, 1.09 GB, 51.028 %.

*Grande Fratello*'s cabinet came out 74 % textures. The nearest comparable
figure here is that **74.773 %** of what the ZIP archives hold is DDS. The two
numbers are over different denominators and their agreement to a third of a
percent is a coincidence; it is recorded because it is the sort of coincidence
that gets mistaken for a finding if nobody writes down that it is one.

The figure that is not a coincidence is the last line. The program that runs
all of this is **492,032 bytes — 0.02304 %** of the tree it manages, one part
in 4,340.
