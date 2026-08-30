# 04 — Six bytes that say `codice`

Six of the eight files on this disc are 396,428 bytes together — 0.0356 % of
the image. Five of them are what they look like. The sixth is the copy
protection of a 1.11 GB commercial DVD, and it is six bytes long.

## The file

```
$ xxd _work/iso/Installer/Installer.spf
00000000: 636f 6469 6365                           codice
```

That is the whole file. Not a header, not a magic number, not a truncated
anything: the ASCII word `codice` — Italian for *code* — with no terminator
and no newline. Six bytes, dated 6 November 2007, sitting in `Installer\`
between an 86 KB bitmap and a 1.03 GB installer.

The obvious joke was available before any of the rest of this session was
done, and the instruction was not to make it until everything else had been
measured. That turned out to be the right order, because the measurement is
better than the joke.

## What reads it

The game's own executable, `bin\release\Lucignolo.exe`, 492,032 bytes,
extracted from the installer in [chapter 05](05-opening-a-gigabyte.md). Its
`.rdata` section, read with `strdump.py` because this shell has no `strings`:

```
$ python tools/strdump.py _work/game/bin/release/Lucignolo.exe --min 6
00062A40  LUCIGNOLO CD CHECK
00062A54  %c:\Installer\Installer.spf
00062A78  Nessun DVD presente nel driver.
00062A98  Prego, inserire il DVD di "Lucignolo il Videogioco"
00062AD0  E' stato inserito il DVD sbagliato o non
00062AFA   stato riconosciuto il supporto.
00062B1B  Prego, inserire il DVD di "Lucignolo il Videogioco"
00062B50  codice
```

Eight consecutive strings, in order, in the same block. A format string with a
`%c` where a drive letter goes, a path to `Installer\Installer.spf`, three
Italian error messages, and then the literal `codice`.

The check is: walk the drive letters, open `<letter>:\Installer\Installer.spf`,
and compare its contents against the string `codice`. That is the disc
protection. There is no serial number, no key file, no sector-level trick, no
weak sector, no bad-block signature — nothing that would need the physical
medium at all. A directory called `Installer` containing a six-byte text file
on any drive the machine can see will satisfy it.

Two details are worth their own line. The internal label says `LUCIGNOLO CD
CHECK` and all three user-facing messages say **DVD** — `Nessun DVD presente
nel driver`, *no DVD in the drive*. And 1,114,767,360 bytes does not fit on a
CD, so the product this image came from was a DVD-ROM. The developer named the
routine after the medium the previous generation of Italian games used, and
wrote the messages for the one they were actually shipping on.

The word `codice` occurs exactly twice in everything this session extracted:

```
$ python tools/hunt.py _work/iso _work/game/bin --tokens codice
codice                  2
      Installer.spf +0x0
      Lucignolo.exe +0x62B50
```

Once as the file, once as the constant it is compared against. Nowhere else in
37 files and 13.4 million printable runs. That is what makes this a
measurement and not a reading: the two ends of the comparison are the only two
occurrences, and `hunt.py` looked at everything.

## The other five

**`autorun.inf`** — 88 bytes, CRLF, no trailing newline, quoted in full in
[chapter 03](03-two-installers-one-of-which-installs-nothing.md). It opens
`setup.exe`, takes its icon from `Installer\Lucignolo.ico`, and labels the
volume `Lucignolo il videogioco`. Note that the label the disc *displays* and
the label the disc *is* are different strings: `autorun.inf` says `Lucignolo il
videogioco`, the volume identifier says `Disc 13 291107`.

**`license_it.txt`** — 54 bytes, and 54 bytes is the whole document:

```
$ xxd _work/iso/Installer/license_it.txt
00000000: 4669 6c65 2064 6920 6163 636f 7264 6f20  File di accordo
00000010: 6469 206c 6963 656e 7a61 0d0a 0d0a 4c69  di licenza....Li
00000020: 6e67 7561 203a 2049 7461 6c69 616e 6f0d  ngua : Italiano.
00000030: 0a0d 0a47 5549                           ...GUI
```

```
File di accordo di licenza

Lingua : Italiano

GUI
```

A licence agreement file whose entire content is the words *licence agreement
file*, the language it is in, and the word `GUI`. It is dated 16 April 2007,
which makes it the **oldest file on the disc** by four months. Nothing on the
disc reads it. It has the shape of a template that somebody's installer
front-end generates and expects to have replaced, left behind when the front
end was replaced by Inno Setup.

**`logo_installer.bmp`** — 92 × 314, 24 bits per pixel, uncompressed, and the
header does not quite add up:

```
$ python tools/bmp.py _work/iso/Installer/logo_installer.bmp
size             : 86720 bytes
declared size    : 86720   == actual
pixel data at    : 54
dimensions       : 92 x 314, 24 bpp, 1 plane(s)
compression      : 0 BI_RGB (none)
row stride       : 276   (92 * 24 bits rounded up to 4 bytes)
pixel bytes      : 86664
biSizeImage      : 86666   differs by +2
pixel offset + pixels : 86718   file is 86720   differs by +2
trailing bytes   : 2  0000   all zero: True
```

92 × 3 = 276 bytes per row, which is already a multiple of four, so there is no
scanline padding to account for. The `biSizeImage` field claims **86,666**
bytes of pixels where there are 86,664, and the file carries two trailing zero
bytes to match its own over-declaration. Two bytes wrong, consistently wrong
in both places. Also unread by anything on the disc.

A 92-pixel-wide, 314-pixel-tall image is the vertical strip down the left side
of a wizard dialog. Inno Setup's own `WizardImageFile` is 164 × 314 by
default — the same height, a different width. This bitmap was cut for a wizard
that was 314 pixels tall and 72 pixels narrower, which is another sign that
the `Installer\` folder was furnished for a different installer than the one
that shipped.

**`Lucignolo.ico`** — one image, and the directory entry closes exactly:

```
ICO reserved 0 type 1 images 1
  image 0: 64x64 colours=0 planes=0 bitcount=0 bytes=5672 offset=22
  22 + 5672 = 5694 = file size
```

64 × 64 is not one of the standard Windows icon sizes; 16, 32 and 48 are.
`gf.ico` on the *Grande Fratello* disc was also a single 64 × 64 image. That
is worth exactly this sentence and no chapter: two studios four years apart,
two different tools, and 64 × 64 is what you get when somebody resizes a
bitmap by hand and takes the round number.

**`directx_9c_redist.exe`** — 35,113,704 bytes of Microsoft's DirectX 9.0c
end-user redistributable, dated 28 November 2007, run by `setup.exe` as the
first of its two `[Run]` entries. 3.1499 % of the disc.

## What the six small files add up to

396,428 bytes. Of those, 86,720 are a bitmap nothing displays, 5,694 are an
icon the autorun displays, 54 are a licence that is not one, 88 are the
autorun itself, and **6 are the reason the game agrees to start**.
