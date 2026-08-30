# 07 — Three clocks, and one second

`pc-grandefratello-doc` argued that InstallShield Developer 7.01 wrote **local
time** into three fields that the OLE compound-document specification reserves
for UTC. It got there by causality: read as UTC, the MSI's save time would
fall nine minutes *after* the directory records of the disc containing it,
which is impossible. That was a correct inference and it was an inference.

This disc has the same class of problem, in a sharper form, and it can be
settled by direct measurement instead — because there are three clocks here
and two of them are stamped one second apart by two different programs.

## The contradiction, stated first

The image declares two different time zones for the same instant.

```
$ python tools/iso9660.py "Lucignolo Il Videogioco.iso" --vd
=== descriptor at sector 17, type 2 ===
  creation date  : 2007-11-29 12:36:14.33     GMT+0  raw b'2007112912361433'
```

```
$ python tools/iso9660.py "Lucignolo Il Videogioco.iso" --tree --joliet
/DirectX9.0c/       27   2007-11-29 12:36:14   +4
/Installer/         28   2007-11-29 12:36:14   +4
```

The same value — 2007-11-29 12:36:14 — appears in the supplementary volume
descriptor flagged **GMT+0**, and in the two directory records flagged **+4
quarter-hours**, which is UTC+1. Written by the same program, into the same
image, in the same second, in two adjacent sectors. One of the two labels is
wrong and the value cannot be both.

Italy in late November is UTC+1. So either the value is local and the
descriptor's zone field is an unfilled default, or the value is UTC and the
directory records' zone field is wrong. The disc alone cannot say which,
because the burn is the only event and it has only one timestamp.

## The clock inside the installer

Inno Setup records the source file's modification time in each
`TSetupFileLocationEntry`, and it records **whether that time is UTC** in a
flag on the same record. The flag is `foTimeStampInUTC`, bit 2 of the 16-bit
`Flags` field.

```
$ python tools/clocks.py "Lucignolo Il Videogioco.iso" \
      _work/iso/Installer/Lucignolo.exe _work/game/bin/release/Lucignolo.exe
  file location entries          : 2440
  carrying foTimeStampInUTC      : 0
  therefore the timestamps are   : LOCAL time
```

Zero of 2,440. Every one of the 2,440 timestamps inside this installer is the
build machine's **local** time, and the installer says so in its own metadata
rather than leaving it to be guessed.

That is one clock. The second one is inside a file the first one describes.

## The one second

The game executable is a Microsoft PE with a COFF header timestamp. The
linker writes that field in UTC — it is defined as seconds since the Unix
epoch, it has no zone field, and there is nowhere for a local offset to hide.

```
$ python tools/clocks.py "Lucignolo Il Videogioco.iso" \
      _work/iso/Installer/Lucignolo.exe _work/game/bin/release/Lucignolo.exe
  the game executable            : 2007-11-21 22:27:52   (Inno, local)
  COFF timestamp                 : 1195680473 = 2007-11-21 21:27:53 UTC
  Inno (local) minus COFF (UTC)  : 0:59:59
  so local time is               : UTC+1, with 1 s of link-to-close lag
```

Fifty-nine minutes and fifty-nine seconds.

The linker stamped the header at 21:27:53 UTC. The filesystem stamped the
file's modification time one second later, when the linker closed it, and Inno
recorded that as 22:27:52 in local time. **Local is UTC+1, exactly, and the
one-second remainder is the file being written after its own header was
composed.**

There is no arithmetic that produces 59:59 from any other offset, and there is
no interpretation in which a file's modification time precedes the linking of
its contents. The build machine ran on UTC+1, which is Italy in November, and
the Inno timestamps are local.

So the ISO directory records — which carry the same file's modification time
one step further along the chain, into
`/Installer/Lucignolo.exe   2007-11-22 00:26:50   +4` — are declaring the zone
they actually mean. **The `+4` is truthful and the volume descriptor's `GMT+0`
is Burn4Free leaving a field at zero.**

## What the third clock then measures

With the zones settled, two timestamps that could not previously be subtracted
can be:

```
last file packed                     : 2007-11-21 23:32:40  {app}\media\Sentence\sentence.ssd
ISO mtime of Installer/Lucignolo.exe : 2007-11-22 00:26:50
elapsed                              : 0:54:10
```

The last of the 2,440 files went into the archive at 23:32:40. The installer
that contains them all has a modification time of 00:26:50 the following
morning. **Fifty-four minutes and ten seconds** — one LZMA pass, solid mode,
8 MiB dictionary, over 1,411,108,085 bytes, on a 2007 machine.

That is not a claim about how long the compile took; it is a claim about the
interval between the last source file being read and the output file being
closed, which is what the compile occupied. It is offered as the figure it is.

The order of the last few minutes of that build is legible too:

```
2007-11-21 21:27:53 UTC   the game executable is linked
2007-11-21 22:27:52 local the executable's file is closed
2007-11-21 23:17:18 local MScene001.zip                (first of the scene archives)
2007-11-21 23:30:54 local Scene039.zip                 (last of the scene archives)
2007-11-21 23:32:40 local media/Sentence/sentence.ssd  (last file of all)
2007-11-22 00:26:50 local Installer/Lucignolo.exe closed
```

The forty-eight scene archives were rebuilt in one run lasting about thirteen
and a half minutes, the dialogue file was written last, and the installer was
compiled overnight.

## The note back to `pc-grandefratello-doc`

The finding there stands: the InstallShield inference is sound for that disc.
What this disc adds is that **the inference does not generalise, and it should
not be extended to other writers without a measurement**.

Three programs wrote timestamps into this one image and they use three
conventions:

| writer | field | convention |
|---|---|---|
| Microsoft's linker | PE COFF timestamp | UTC, by definition, no zone field |
| Inno Setup 5.2.1 | `TSetupFileLocationEntry.SourceTimeStamp` | local, with a flag that says so |
| Burn4Free | ISO directory records | local, correctly flagged `+4` |
| Burn4Free | volume descriptor zone field | left at 0, meaning `GMT+0`, and wrong |

The last two are the same program, in the same image, disagreeing with itself
across two sectors. Whatever rule one derives about time zones on one disc,
that is how far it can be carried: to the writer, in the version that wrote
it, in the field it wrote.

The useful general point is smaller and more durable than a rule about
InstallShield. **A timestamp is worth what its zone field is worth, and a zone
field is worth checking against a clock from a different program.** This disc
had one available — a COFF header — and it cost one subtraction.
