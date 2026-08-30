# 03 — Two installers, one of which installs nothing

The disc has two executables that are not Microsoft's. Both are Inno Setup
5.2.1, both were built by the same copy of the compiler, and one of them
contains no files at all.

## They are the same program with different cargo

An Inno Setup installer is a small Delphi loader stub with three data areas
appended, located by a fixed table:

```
$ python tools/inno.py _work/iso/setup.exe --ldr
table at            : 0xC988
ID                  : b'rDlPtS\xcd\xe6\xd7{\x0b*'  OK
Version             : 1
TotalSize           : 303866   == file size
OffsetEXE           : 74776
UncompressedSizeEXE : 681984
CRCEXE              : 0xAEA434B7
Offset0 (header)    : 54272
Offset1 (file data) : 54272
TableCRC            : 0x5A6B2FC6   computed 0x5A6B2FC6   OK

accounting, in file order:
  stub + PE sections            0 .. 54272               54272 bytes
  file data                 54272 .. 54272                   0 bytes
  setup header              54272 .. 74776               20504 bytes
  compressed setup.e32      74776 .. 303866             229090 bytes
  sum                                                  303866 bytes  == file size
```

```
$ python tools/inno.py _work/iso/Installer/Lucignolo.exe --ldr
TotalSize           : 1078935840   == file size
OffsetEXE           : 1078706750
UncompressedSizeEXE : 681984
CRCEXE              : 0xAEA434B7
Offset0 (header)    : 1078606773
Offset1 (file data) : 54272
TableCRC            : 0x1B877FD2   computed 0x1B877FD2   OK

accounting, in file order:
  stub + PE sections            0 .. 54272               54272 bytes
  file data                 54272 .. 1078606773     1078552501 bytes
  setup header         1078606773 .. 1078706750          99977 bytes
  compressed setup.e32 1078706750 .. 1078935840         229090 bytes
  sum                                            1078935840 bytes  == file size
```

Both accountings close exactly on the file size with nothing unallocated.

`UncompressedSizeEXE` is **681,984** in both and `CRCEXE` is **0xAEA434B7** in
both, and the compressed area is 229,090 bytes in both. That is not a family
resemblance, it is the same bytes: the two files carry a byte-identical copy
of the same `setup.e32`, which is the actual Inno Setup engine that the loader
decompresses and runs.

```
$ python tools/inno.py _work/iso/setup.exe --blocks
=== setup.e32 at 74776 ===
  stored_size       : 229081 (framed)
  compressed flag   : 1  (LZMA1)
  chunks of 4096    : 56, 0 with a bad CRC
  LZMA1 properties  : 0x5D  lc=3 lp=0 pb=2 dict=2097152
  decompressed      : 681984 bytes
  matches UncompressedSizeEXE : True
```

681,984 bytes out, exactly the declared figure, and none of the 56 framing
CRCs fails. (The tool also reports that the CRC of the decompressed result
does not equal `CRCEXE`; that is a question about what `CRCEXE` covers, not
about the decompression, and it is in
[open questions](11-open-questions.md).)

## `setup.exe` has no payload

Look at the two offsets again. In the big installer, `Offset1` — the file data
— is 54,272 and `Offset0` — the setup header — is 1,078,606,773, so the layout
is `[stub][1.07 GB of file data][header][engine]`. In `setup.exe`, **`Offset0`
and `Offset1` are both 54,272**: the header begins where the data area begins,
so the data area is zero bytes long.

```
$ python tools/inno.py _work/iso/setup.exe --verify-entries
header block            : 102002 bytes
file entry array        : ABSENT -- Offset0 == Offset1, so the
                          file-data area is zero bytes long and
                          this installer has no payload.
data entries            : 0
```

Zero file entries, zero data entries, 303,866 bytes of program. `setup.exe`
installs nothing. What it does instead is in its setup header, which
decompresses to 102,002 bytes and can be read as a plain sequence of
length-prefixed strings without knowing the schema:

```
$ python tools/inno.py _work/iso/setup.exe --strings --min 2
       0      9  Lucignolo
      13      9  Lucignolo
      26      9  Lucignolo
      43      8  7thsense
      55     30  http://www.7thsensestudios.com
      93     30  http://www.7thsensestudios.com
     127     30  http://www.7thsensestudios.com
     165      7  ?ERROR?
     176      9  (Default)
     205      5  {app}
     505     39  SOFTWARE\7thsense\LucignoloIlVideogioco
     831      7  italian
   13321     39  {src}\DirectX9.0c\directx_9c_redist.exe
   13384     37  Installa DirectX 9.0c redistributable
   13476     29  {src}\Installer\Lucignolo.exe
   13529     32  Installa Lucignolo il videogioco
```

Two `[Run]` entries, with their Italian descriptions. `setup.exe` is a menu:
it offers to run Microsoft's DirectX redistributable and then to run the real
installer, both from `{src}` — the disc it was started from. `autorun.inf`
points at it and nothing else:

```
$ cat -A _work/iso/autorun.inf
[autorun]^M$
^M$
open=setup.exe^M$
icon=Installer\Lucignolo.ico^M$
label=Lucignolo il videogioco
```

88 bytes, CRLF throughout, and no newline after the last line. `DefaultDirName`
in `setup.exe` reads `?ERROR?`, which is Inno's own placeholder for a
directive that was never set — correct for an installer that never installs
anywhere.

## The name

```
      43      8  7thsense
      55     30  http://www.7thsensestudios.com
     505     39  SOFTWARE\7thsense\LucignoloIlVideogioco
```

and in the version resource of the loader stub:

```
$ python tools/pe.py _work/iso/setup.exe
VS_VERSIONINFO      : at file offset 51662
      Comments        This installation was built with Inno Setup.
      CompanyName     7thsense
      FileDescription Lucignolo Setup
```

**7thsense**, with a website. This is the only name on the disc outside the
gigabyte, and it is the developer's. Chapter [06](06-ogre-one-two-four-dagon.md)
finds the fuller form — `7Th Sense s.r.l.` — written into all forty-eight of
the game's scene files.

What is *not* there is anybody else. No publisher, no distributor, no
licensor, no broadcaster. The volume's publisher and data-preparer fields are
blank, the game executable has no version resource at all, and a search of the
entire installed tree — all 2,440 files — for the obvious candidates returns
nothing:

```
$ python tools/hunt.py _work/game --tokens 2lite Halifax Mediaset "Italia 1" Endemol
2lite                   0
Halifax                 0
Mediaset                0
Italia 1                0
Endemol                 0
```

*Grande Fratello* carried `prodotto su licenza ufficiale di Endemol Italia
S.p.A.` in its credits roll. Here the credits are two minutes seventeen of
video ([chapter 08](08-six-minutes-of-cinepak.md)) and this repository cannot
read them without decoding a codec, so the honest statement is narrow and it
is this: **outside `credits.avi`, no file on this disc names anyone but the
developer.**

## Both loaders are Delphi, and both lie about their date

```
$ python tools/pe.py _work/iso/setup.exe
COFF timestamp      : 708992537  1992-06-19 22:22:17 UTC
linker version      : 2.25
Rich header         : ABSENT
section         vaddr      vsize     rawoff    rawsize  entropy
CODE       0x00001000      37228 0x00000400      37376    6.565
DATA       0x0000B000        588 0x00009600       1024    2.734
BSS        0x0000C000        3656 0x00009A00          0    0.000
.idata     0x0000D000        2384 0x00009A00       2560    4.431
.tls       0x0000E000           8 0x0000A400          0    0.000
.rdata     0x0000F000          24 0x0000A400        512    0.204
.reloc     0x00010000        2228 0x0000A600          0    0.000
.rsrc      0x00011000       11284 0x0000A600      11776    4.233
sum of raw section sizes: 53248 of 303866 file bytes (17.52 %)
```

Section names `CODE`/`DATA`/`BSS` and a missing Rich header: a Borland
toolchain, not Microsoft's. The COFF timestamp reads **19 June 1992** on both
files, which is not a date — it is the constant that the Delphi linker writes
into every binary it produces. Any attempt to date these two files from their
PE headers gets 1992, and any attempt to date them from each other gets the
same wrong answer twice.

The dates that do work are elsewhere, and there are three of them. That is
[chapter 07](07-three-clocks-and-one-second.md).

## What is left over

`Lucignolo.ico` is used: `autorun.inf` names it. `Installer.spf` is used, and
by something nobody would guess — that is [chapter 04](04-six-bytes-that-say-codice.md).

The other two are not used by anything on the disc:

```
$ python tools/hunt.py _work/iso _work/game/bin --tokens license_it logo_installer
license_it              0
logo_installer          0
```

Zero hits in 37 files and 13.4 million printable runs. Neither installer's
header names them, neither executable references them, and the game does not
either. `license_it.txt` (54 bytes) and `logo_installer.bmp` (86,720 bytes)
are on the disc and nothing reads them.
