# 10 — Four Italian discs, and nothing at all

`pc-grandefratello-doc` closed with a chapter called *Three Italian discs and
one DLL*. Its point was that comparing three discs from two studios said
almost nothing, and that the one thing all three shared — `fmod.dll` —
belonged to none of them. This is the fourth disc, and it is the first that
can be set against a genuine like-for-like: two tie-ins to Mediaset television
programmes, four years apart.

The result is that the comparison now says less than it did.

## Zero

```
$ python tools/discdiff.py \
    "D:/Homebrew7/pc-zerocomico-doc/_work/iso" \
    "D:/Homebrew7/pc-bloodandlace-doc/_work/iso" \
    "D:/Homebrew7/pc-grandefratello-doc/_work/cab" \
    _work/game
Zero Comico          2862 files,   2371 distinct,    502623549 bytes
Blood & Lace         6918 files,   5528 distinct,    510213970 bytes
Grande Fratello      2934 files,   2455 distinct,    171725776 bytes
Lucignolo            2440 files,   2419 distinct,   1411108085 bytes

-- Zero Comico vs Blood & Lace     files hashing the same on both   37
-- Zero Comico vs Grande Fratello  files hashing the same on both    0
-- Zero Comico vs Lucignolo        files hashing the same on both    0
-- Blood & Lace vs Grande Fratello files hashing the same on both    0
-- Blood & Lace vs Lucignolo       files hashing the same on both    0
-- Grande Fratello vs Lucignolo    files hashing the same on both    0
```

**Not one file on this disc is byte-identical to any file on any of the other
three**, out of 2,440 against 12,714. The 37 crossings that do exist are the
two GMM discs, which share a studio and an engine.

By name it is nearly as empty:

```
$ python tools/discdiff.py ... --by-name
Zero Comico     vs Blood & Lace     basenames on both discs  348, bytes differ on 319
Zero Comico     vs Grande Fratello  basenames on both discs    1  (fmod.dll)
Blood & Lace    vs Grande Fratello  basenames on both discs    1  (fmod.dll)
Zero Comico     vs Lucignolo        basenames on both discs    0
Grande Fratello vs Lucignolo        basenames on both discs    0
Blood & Lace    vs Lucignolo        basenames on both discs    1  (credits.avi)

common to all four        : []
common to the first three : ['fmod.dll']
```

**The set of filenames common to all four discs is empty.**

`fmod.dll` does not survive. It was on all three of the earlier discs — two
studios, two engines, three games across two years, and the only library all
of them chose was Firelight's. This game chose **Audiere**, an unrelated open
source library, and imports three functions from it. The one thread running
through the collection's Italian PC games ran out at the fourth disc, and it
ran out in the ordinary way: somebody picked a different library.

What is left is one shared basename, and it is the file this repository could
not open:

| | bytes | codec |
|---|---|---|
| Blood & Lace, `credits.avi` | 23,470,592 | Indeo-era AVI, 1,140 index entries, 13.95 % keyframes |
| Lucignolo, `credits.avi` | 68,803,162 | Cinepak, 512 × 512, 2 min 17 s |

Two Italian adventure games, six years apart, both of which put their credits
in a file called `credits.avi` and neither of which put them in text. That is
a naming convention, not a connection.

## Disc against disc

Continuing the previous repository's table, with this disc in the first
column. The Lucignolo figures are the burn's, not the product's — see
[chapter 01](01-a-disc-that-names-its-burner-and-nobody-else.md).

| | **Lucignolo** | **Grande Fratello** | **Blood & Lace** | **Zero Comico** |
|---|---|---|---|---|
| studio | 7Th Sense s.r.l. | Trecision, Genoa | GMM Entertainment, Tortona | GMM Entertainment |
| year on the disc | 2007 | 2003 | 2001 | 2001 |
| image bytes | **1,114,767,360** | 256,364,544 | 519,358,464 | 506,378,240 |
| files / directories on the disc | **8 / 2** | 20 / 5 | 6,918 / 185 | 2,862 / 97 |
| mean bytes per disc file | **139,305,747** | 12,797,772 | 73,752 | 175,619 |
| distinct file timestamps | **8 of 8** | 1 of 20 | 1,655 | 629 |
| application identifier | `WWW.BURN4FREE.COM` | `TRECISION` | `NERO - BURNING ROM` | `NERO___BURNING_ROM` |
| data preparer | *(blank)* | a person's surname | — | — |
| trailing zero sectors | **none** | 155 | 155 | 155 |
| DirectX on the disc | 9.0c, **3.1499 %** | 8.1 ×4, 15.57 % | — | 8.0 |
| installer | Inno Setup 5.2.1 | InstallShield Developer 7.01 | InstallShield | InstallShield |
| payload container | one solid LZMA chunk | `Data1.cab` | — | — |
| container ratio | **1.3083×** | 3.3773× | — | — |
| files installed | 2,440 | 2,934 | — | — |
| audio middleware | **Audiere** | FMOD | FMOD | FMOD |
| game logic | XML, plain text | stack VM in the executable | — | — |
| footage from the programme | **6 min 37.5 s** | 11 min 53 s | — | 13 min |

Four rows in that table are worth reading twice, and only one of them is
flattering to nobody.

**The disc with the worst reputation spends the highest share of itself on the
game.** *Grande Fratello* gave 15.57 % of a 256 MB disc to four copies of
DirectX 8.1. This one gives 3.1499 % of a 1.11 GB disc to one copy of 9.0c,
and 96.7857 % to the installer. That is arithmetic about redistributables and
it is not a defence of anything; it is just what the two discs did with their
space.

**Eight timestamps on eight files against one on twenty.** Trecision built its
disc so that every file carried the same second; this one carries eight
distinct dates spanning seven months, and inside the installer there are 2,440
source timestamps across 44 distinct days. It is the difference between a disc
mastered in one operation and a disc assembled from a working tree — and it is
also the difference between a studio's own master and a stranger's burn.

**The later tie-in has 56 % as much television in it.** 6 min 37.5 s against
11 min 53 s, on a disc four and a third times the size.

**Two different answers to the same problem.** Both games needed a way to say
*when the player clicks this, run that*. Trecision wrote a stack virtual
machine with reserved words, compiled it into the executable, and it took a
chapter of `pc-grandefratello-doc` to recover the language. 7Th Sense wrote 49
verb names into XML files and shipped them in plain text, where 1,002 of them
can be counted with `xml.etree` in one line. Neither is better. They are
2003 and 2007, and the second one is legible.

## Where this says nothing

The previous repository wrote that three discs are not a national school and
two studios are not an industry. Four discs and three studios are not either,
and this chapter should be read as the negative result it is:

- there is no shared technology between the two Mediaset tie-ins. Different
  decade of engine, different installer, different audio library, different
  compression, different scripting, different everything;
- there is no shared supplier. No middleware DLL, no redistributable, no
  tool, not one byte;
- there is no shared shape. One disc is 20 files of which 4 are DirectX; the
  other is 8 files of which 1 is 96.79 % of the disc;
- and the one property they *do* share — being a licensed tie-in to a
  Mediaset programme — is invisible in the files of the fourth disc, because
  `pc-grandefratello-doc` found `prodotto su licenza ufficiale di Endemol
  Italia S.p.A.` inside an executable and this disc names nobody outside
  `credits.avi`.

The one thing four discs now establish that three did not is a null result
with a slightly better shape: **the only file any two of these discs share is
between the two that share a studio**, and every other crossing is zero. That
is a small finding, it took `discdiff.py` two minutes, and it is worth
recording precisely because it closes a question the previous chapter left
half-open.
