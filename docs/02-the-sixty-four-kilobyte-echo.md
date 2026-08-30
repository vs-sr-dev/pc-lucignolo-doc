# 02 — The sixty-four kilobyte echo

Three discs in this collection end with 155 sectors of zeros and two
repositories have argued about why. This one ends with 3,334 bytes that are
not zeros, and the reason turns out to be completely determined — the first
padding question in this collection that closes rather than opening.

## The sector that should not be there

The volume descriptor declares 544,319 sectors. The file is 544,320.

```
$ python tools/iso9660.py "Lucignolo Il Videogioco.iso" --gaps
   sector  544319  x1        NON-ZERO  20 78 D5 E4 8E B3 78 58 04 0C CB 42 CC F0 F0 B9
```

One sector past the end, and full of something. Not zeros, not a repeating
pattern, not a recognisable header:

```
$ python -c "
import collections
f=open('Lucignolo Il Videogioco.iso','rb'); f.seek(544319*2048); s=f.read(2048)
print('non-zero bytes', sum(1 for b in s if b), 'distinct values', len(set(s)))"
non-zero bytes 2039 distinct values 256
```

All 256 byte values present in 2,048 bytes. That is the profile of compressed
data or of an uninitialised buffer, and there is a cheap way to tell which:
look for it elsewhere in the image.

```
$ python -c "
import mmap
m=mmap.mmap(open('Lucignolo Il Videogioco.iso','rb').fileno(),0,access=mmap.ACCESS_READ)
pat=m[544319*2048:544319*2048+32]
i=0
while True:
    i=m.find(pat,i)
    if i<0: break
    print(i, i//2048); i+=1"
1114385958 544133
1114451494 544165
1114699776 544287
1114765312 544319
```

Four hits, in two pairs. `1114451494 − 1114385958 = 65536`. And
`1114765312 − 1114699776 = 65536`.

Sixty-four kilobytes.

## Eight files out of eight

Once the distance is known the check is mechanical, and `padecho.py` takes the
extents out of the ISO's own directory records so that it cannot be accused of
having been aimed at the answer:

```
$ python tools/padecho.py "Lucignolo Il Videogioco.iso"
image bytes            : 1114767360
a multiple of 65536    : True   (17010 whole buffers)
declared volume ends at: 1114765312
echo distance tested   : 65536

file                              end    pad  nonzero    echo   back    fwd
DIRECTX_9C_REO               35420904   1304     1301    True     +0     +0
INSTALLER.SPFO               35422214   2042     2033    True     +0     +0
LICENSE_IT.TXO               35424310   1994     1978    True     +0     +0
LOGO_INSTALLEO               35513024   1344      662    True     +0     +0
LUCIGNOLO.EXEO             1114450208   1760     1754    True     +0     +0
LUCIGNOLO.ICOO             1114457662    450      447    True     +0     +0
AUTORUN.INF                1114458200   1960     1953    True     +0     +0
SETUP.EXE                  1114764026   1286     1282    True     +0  +2048
```

Every one of the eight files. The bytes between the end of the file and the
end of its last sector are **byte-for-byte identical to the bytes 65,536
earlier in the image**, and they are that for the whole padding and for
nothing else: the `back` and `fwd` columns extend the comparison in both
directions and it stops dead at the file's last byte and at the sector
boundary, `+0` and `+0`, on seven files out of eight.

The eighth is `setup.exe`, the last file on the disc, and its equality runs
`+2048` past the sector boundary — which is the extra sector.

## What that means, mechanically

The writer keeps a 64 KiB output buffer. The image begins at zero and is
**exactly 17,010 whole buffers long**:

```
1114767360 / 65536 = 17010.0
```

The buffer is therefore aligned to the image throughout. When the writer needs
to pad a file's last sector, it does not write anything into the padding — it
advances the write pointer over it. Those buffer positions still hold what the
buffer held one lap earlier, which is the data written 65,536 bytes before.
And at the end of the image the same thing happens on a larger scale: the ISO
content stops at 1,114,764,026, the writer flushes whole buffers, so the file
is rounded up to the next 65,536 boundary and 3,334 stale bytes go out with
it.

```
bytes after the last file's last byte : 3334
that region is an echo at -65536      : True
rounding the image up to a whole 65536: 3334 bytes needed
```

3,334 is exactly the number needed and exactly the number present. Of those,
1,286 are `setup.exe`'s sector padding and 2,048 are the sector past the
declared volume — which is why the volume space size is 544,319 and the file
holds 544,320. **The missing sector is not missing. It is a rounding.**

The stale content in the tail is a delayed copy of `setup.exe` itself, from
65,536 bytes earlier in `setup.exe`. The disc's final sector is the disc's own
installer, echoed.

## The one file where the echo is mostly zeros

`logo_installer.bmp` has 1,344 padding bytes and only 662 of them are
non-zero, against 1,301 of 1,304 for DirectX and 1,282 of 1,286 for
`setup.exe`. That is not a different mechanism — the echo test passes on it
like the others. It is that the bytes 65,536 earlier are inside a 24-bit
uncompressed bitmap with flat areas in it, and flat areas in a bitmap are runs
of equal bytes, some of which are zero. The echo faithfully reproduces
whatever was there, including the boring parts.

## What this does and does not say about the 155

`pc-bloodandlace-doc` observed that three discs ended with exactly 155 zero
sectors and proposed that this was a signature of Nero. `pc-grandefratello-doc`
read the P channel of a real subchannel dump, found the pause flag high on
exactly 150 blocks, and reduced the claim to **150 sectors of Red Book
post-gap that every data track has, plus five that nobody can explain**.

This disc was going to be the fourth data point. It is, and it points
somewhere else entirely: it has no zero tail, it has a 64 KiB round-up whose
mechanism is fully determined, and it has 121 zero sectors at the *front*
instead. Burn4Free is not the program that wrote the other three, and a fourth
program behaving differently is not evidence about the first three.

So the five stay open. What has changed is that this collection now has one
trailing-padding pattern it can explain to the byte and one it cannot, and the
difference between them is instructive: the explicable one was explicable
because the image happened to be an exact multiple of the buffer size, and
that single arithmetic fact carried the whole argument. The 155 have no such
fact attached to them yet.

## A note on what the padding leaks

It should be said plainly, because it is a property of the artefact rather
than a curiosity: **the padding on this image discloses content.** 11,140
bytes across the eight files are a verbatim copy of data from elsewhere in the
image. Here that is harmless — the source is the same disc — but a writer that
does not clear its output buffer between files is a writer that will copy
whatever was in memory, and on a multi-session or multi-source job that would
be somebody else's data.

Whether Burn4Free does that under other conditions is not something one image
can answer, and this repository does not have a second one to compare.
