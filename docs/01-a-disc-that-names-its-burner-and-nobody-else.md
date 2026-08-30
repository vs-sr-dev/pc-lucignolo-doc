# 01 — A disc that names its burner, and nobody else

## What this repository is looking at, and what it is not

**This session did not have the pressed disc.** The user was asked before any
measurement was taken, in those words — *the original pressed disc, or only
this ISO?* — and the answer was: only the ISO.

That matters more here than on any of the three discs before it, because of
what the volume says about itself:

```
$ python tools/iso9660.py "Lucignolo Il Videogioco.iso" --vd
  application identifier        : 'WWW.BURN4FREE.COM'
  volume identifier             : 'DISC 13 291107'
  data preparer identifier      : ''   (blank)
  publisher identifier          : ''   (blank)
  creation date                 : 2007-11-29 12:36:16.22     GMT+0
```

Burn4Free is a free consumer CD/DVD writing program. No publisher presses a
disc with a freeware download page in the application identifier field, and no
publisher labels a volume `DISC 13 291107` — disc thirteen, 29/11/07. Somebody
was burning a stack, and this was the thirteenth.

So the volume metadata in this chapter describes **a home re-master made by an
unidentified third party on 29 November 2007**, not the product. Where a
figure below depends on that metadata it is marked. Where it depends on the
file contents, it does not — the file contents are the game's, and the
[chapters after the fourth](05-opening-a-gigabyte.md) live entirely there.

This is a **regression in what can be known** relative to
`pc-grandefratello-doc`. That disc arrived as a CloneCD set with 2,352-byte
raw sectors and twelve megabytes of subchannel, which is what let it say
anything at all about the object rather than about the filesystem sitting on
it. Here:

```
$ python -c "import os; n=os.path.getsize('Lucignolo Il Videogioco.iso'); print(n, n/2048, n%2048)"
1114767360 544320.0 0
```

544,320 sectors of exactly 2,048 bytes and no remainder. There is no sync
pattern, no sector header, no EDC, no ECC, no P channel and no Q channel.
`rawsect.py`, `ccd.py` and `subch.py` — three tools written for the previous
disc, one of them only two sessions old — **have nothing to read here**, and
say so in [the tools chapter](13-tools.md) rather than being run to fill a
table.

Three consequences follow, and they are the honest boundary of this
repository:

- nothing can be said about whether this image was read off a disc or built
  from a directory tree, because a cooked ISO looks identical either way;
- nothing can be said about the pressing, the mastering house, the lead-out,
  or any physical property;
- the eight file timestamps **may still be good**, because a program that
  builds an ISO from a folder copies the source files' dates. Separating the
  dates that belong to the product from the dates that belong to the burn is
  real work, and [chapter 07](07-three-clocks-and-one-second.md) does it with
  three independent clocks.

## Three descriptors, and the two of them disagree about capital letters

```
$ python tools/iso9660.py "Lucignolo Il Videogioco.iso" --vd
descriptors      : 3
   sector  16  type   1  primary
   sector  17  type   2  supplementary/enhanced
   sector  18  type 255  terminator
```

The standard shape. What is not standard is that the primary and the
supplementary do not agree:

| field | primary (sector 16) | supplementary (sector 17) |
|---|---|---|
| volume identifier | `DISC 13 291107` | `Disc 13 291107` |
| application identifier | `WWW.BURN4FREE.COM` | `www.burn4free.com` |
| creation date | 2007-11-29 12:36:**16**.22 | 2007-11-29 12:36:**14**.33 |

ISO 9660 restricts the primary descriptor's strings to d-characters, which are
upper case only; Joliet has no such rule. So the writer **upper-cased the
strings for the primary descriptor and left them as typed for the
supplementary one** — which means the supplementary descriptor holds the
label as a human actually entered it. The volume was typed `Disc 13 291107`,
mixed case, and `www.burn4free.com` is the program's own default in its own
lower case.

The two timestamps differ by 1.89 seconds, and the *supplementary* is the
earlier of the two: the descriptors were written in reverse order, or written
at the end of a pass in which the Joliet structures were finalised first.

The Joliet escape sequence is `%/@`:

```
  escape sequences              : b'%/@'
```

`%/@` is UCS-2 **Level 1**; `%/C` is Level 2 and `%/E` is Level 3. All three
previous discs in this collection used `%/E`. Level 1 restricts the encodable
character repertoire, and here that restriction costs nothing at all: every
one of the eight names is plain ASCII, and the Joliet tree and the primary
tree contain the same eight files. The escape is a default of the writing
program, not a decision anybody made.

## The names in the primary namespace are broken

This is the part that a reader would assume is a bug in the reading tool, so
here are the bytes.

```
$ python tools/iso9660.py "Lucignolo Il Videogioco.iso" --tree
/INSTALLER/INSTALLER.SPFO;1                     6    17296
/INSTALLER/LICENSE_IT.TXO;1                    54    17297
/INSTALLER/LOGO_INSTALLEO;1                 86720    17298
/INSTALLER/LUCIGNOLO.EXEO;1            1078935840    17341
/INSTALLER/LUCIGNOLO.ICOO;1                  5694   544166
```

Read straight out of the directory extent at sector 25:

```
  reclen= 50 namelen=16 name=b'INSTALLER.SPFO;1'
  reclen= 50 namelen=16 name=b'LICENSE_IT.TXO;1'
  reclen= 50 namelen=16 name=b'LOGO_INSTALLEO;1'
  reclen= 50 namelen=16 name=b'LUCIGNOLO.EXEO;1'
  reclen= 50 namelen=16 name=b'LUCIGNOLO.ICOO;1'
```

Every long name is cut to thirteen characters and given a fourteenth, and the
fourteenth is always the letter `O`. `LUCIGNOLO.EXE` is thirteen characters
and still gets one: `LUCIGNOLO.EXEO`. `LICENSE_IT.TXT` is fourteen and its
final `T` is replaced: `LICENSE_IT.TXO`. `DIRECTX_9C_REDIST.EXE` becomes
`DIRECTX_9C_REO`. The two short names, `AUTORUN.INF;1` and `SETUP.EXE;1`, are
untouched, and so are both directory names.

The consequence is not cosmetic. A reader that uses the primary namespace
instead of Joliet — DOS, an old mastering tool, a Linux mount with
`-o nojoliet`, anything that predates 1995 — sees a disc on which **the
installer is not an `.exe` and the licence is not a `.txt`**. The extensions
are `EXEO`, `ICOO`, `SPFO`, `TXO` and `REO`. The disc works only because
every reader anyone would plausibly use reads the Joliet tree instead.

Measured against the standard the primary namespace claims to implement:

```
$ python tools/iso9660.py "Lucignolo Il Videogioco.iso" --conform
entries examined                       : 10
file stems longer than 8 characters    : 6
extensions longer than 3 characters    : 3
directory names longer than 8 chars    : 2
directory names containing a dot       : 1
files that would pass ISO 9660 level 1 : 2
   first dir_dot                 : 'DIRECTX9.0C'
```

**Two of ten entries would pass ISO 9660 level 1**, and one of the failures is
a directory called `DIRECTX9.0C`, because directory identifiers are not
allowed a dot at any level.

## The tree, all of it

```
$ python tools/iso9660.py "Lucignolo Il Videogioco.iso" --tree --joliet
/autorun.inf                                    88   544169   2007-11-29 11:11:56  +4
/DirectX9.0c/                                          27     2007-11-29 12:36:14  +4
/Installer/                                            28     2007-11-29 12:36:14  +4
/setup.exe                                  303866   544170   2007-11-28 19:43:00  +4
/DirectX9.0c/directx_9c_redist.exe        35113704      150   2007-11-28 17:53:46  +4
/Installer/Installer.spf                         6    17296   2007-11-06 11:18:04  +4
/Installer/license_it.txt                       54    17297   2007-04-16 15:17:54  +4
/Installer/logo_installer.bmp                86720    17298   2007-08-08 19:19:40  +4
/Installer/Lucignolo.exe                1078935840    17341   2007-11-22 00:26:50  +4
/Installer/Lucignolo.ico                      5694   544166   2007-08-08 14:01:34  +4

directories : 2
files       : 8
file bytes  : 1114445972
image bytes : 1114767360
```

Eight files. Twenty was the smallest this collection had documented, and that
was the previous disc.

```
$ python tools/accounting.py "Lucignolo Il Videogioco.iso" _work/iso _work/game
  Lucignolo.exe                  1078935840    96.7857 % of the image
  directx_9c_redist.exe            35113704     3.1499 % of the image
  setup.exe                          303866     0.0273 % of the image
  logo_installer.bmp                  86720     0.0078 % of the image
  Lucignolo.ico                        5694     0.0005 % of the image
  autorun.inf                            88     0.0000 % of the image
  license_it.txt                         54     0.0000 % of the image
  Installer.spf                           6     0.0000 % of the image
```

One file is **96.7857 %** of the disc. The other seven together are 3.2143 %,
and 3.1499 of those 3.2143 are Microsoft's DirectX redistributable. Everything
that is neither the game's installer nor Microsoft's runtime — all six
remaining files — is **396,428 bytes, 0.0356 % of the image**, and they are
the subject of [chapter 04](04-six-bytes-that-say-codice.md).

It is worth putting that next to the previous disc without dressing it up.
*Grande Fratello* spent **15.57 %** of itself on four copies of DirectX 8.1.
This disc spends **3.1499 %** on one copy of DirectX 9.0c. Proportionally,
the disc that arrives with the worse reputation wastes less of itself.

## The physical order is not the tree order

The extents run: DirectX at sector 150; the three small installer files at
17,296–17,298; the gigabyte installer at 17,341; and then `Lucignolo.ico`,
`autorun.inf` and `setup.exe` at 544,166–544,318, **after** the gigabyte.

```
$ python tools/iso9660.py "Lucignolo Il Videogioco.iso" --gaps
image sectors     : 544320
sectors claimed   : 544196
sectors unclaimed : 124
unclaimed runs    : 4
   sector      23  x1        NON-ZERO  22 00 17 00 00 00 00 00 00 17 00 08 00 00 00 00
   sector      26  x1        NON-ZERO  22 00 1A 00 00 00 00 00 00 1A 00 08 00 00 00 00
   sector      29  x121      all zero  00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00
   sector  544319  x1        NON-ZERO  20 78 D5 E4 8E B3 78 58 04 0C CB 42 CC F0 F0 B9
```

There is **no gap between any two files**: every extent begins where the
previous one's last sector ends. The 124 unclaimed sectors are four runs and
none of them is inter-file padding —

- sectors 23 and 26 are the two root directory records, which the census
  attributes to no file. This is an artefact of the accounting, exactly as it
  was on the previous disc, and not a hole in the image;
- sectors 29–149 are **121 sectors of zeros before the first file**;
- sector 544,319 is one sector past the end of the declared volume and is
  **not zero**.

The system area, sectors 0–15, is 32,768 bytes of zeros.

The 121 zeros exist because the first file extent starts at LBA **150**, and
everything the volume needs — three descriptors at 16–18, four path tables at
19–22, two roots at 23 and 26, four directory extents at 24, 25, 27 and 28 —
fits in the first 29. The writer reserves the rest. 150 sectors is two seconds
at 75 sectors per second, which is the Red Book pre-gap; whether that is why
Burn4Free chose the number is an inference and stays
[an open question](11-open-questions.md), not a claim.

What matters more is the shape of it. Three discs in this collection end with
exactly **155 sectors of zeros**, a pattern `pc-bloodandlace-doc` attributed
to Nero and `pc-grandefratello-doc` reduced to *150 sectors of Red Book
post-gap, proved from the P channel, plus five nobody can explain*. This
disc, the fourth, has **no zero tail at all**. It has 121 zeros at the front
and one non-zero sector at the back.

That is a fourth data point with a different shape, and it does not resolve
the five. Four discs and no explanation is still better than four discs and an
invented one — which is the third session running that this collection has
had to say so, and the fact that it keeps being true is itself worth
recording.

The non-zero sector at the end, on the other hand, resolves completely, and
it takes [the next chapter](02-the-sixty-four-kilobyte-echo.md) to do it.

## Dates

Nine distinct seven-byte date values on ten directory records — the two
directories share one, both stamped at the moment of the burn.

```
$ python tools/iso9660.py "Lucignolo Il Videogioco.iso" --dates
distinct seven-byte values on 10 directory records: 9
```

Every one parses as a valid ECMA-119 date read the way the standard specifies,
and `dates.py` eliminates the alternatives — time_t, FILETIME, DOS date/time,
byte-reversed, shifted, BCD — one hypothesis at a time; seven of the thirty-odd
misreadings land somewhere in 1995–2005 and are still wrong.

**Eight files, eight distinct timestamps**, from 16 April 2007 to 29 November
2007. The previous disc had one timestamp across twenty files. This is the
opposite, and it is the raw material for
[chapter 07](07-three-clocks-and-one-second.md), where the disc's clock is
checked against two clocks inside the executables and turns out to agree with
one of them to the second.

There is one field that has no date at all:

```
  root directory record         : extent 23, 2048 bytes, 1900-00-00 00:00:00 GMT+0
  root date raw                 : 00 00 00 00 00 00 00
```

Seven zero bytes — not a wrong date, an absent one. It is absent in the
supplementary descriptor's root record too, which makes it one code path in
the writer rather than one field it forgot. All eight files have valid dates;
only the two roots do not.
