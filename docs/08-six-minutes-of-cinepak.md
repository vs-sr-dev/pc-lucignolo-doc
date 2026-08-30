# 08 — Six minutes of Cinepak

*Lucignolo* was a late-night magazine programme on Italia 1: a show made of
filmed segments. The obvious question about a television tie-in is how much
television is inside it, and the previous disc in this collection answered
that question with GOP time codes and got seventeen and a half hours of
continuous recording out of nine MPEG-1 clips.

This disc has eight video files and none of that method applies to them,
because they are not MPEG.

## What they are

```
$ python tools/avi.py _work/game/media/video --summary
file                 bytes  duration   frames     fps codec          WxH      kbit/s
bondage.avi       29946138      0:31.2      468   15.00 cvid       512x512        7678
credits.avi       68803162      2:17.1     2056   15.00 cvid       512x512        4016
movie0.avi        18245708      0:37.6      451   12.00 cvid       512x512        3884
movie1.avi        43182868      0:47.9      719   15.00 cvid       512x512        7207
movie2.avi        30773552      0:30.0      450   15.00 cvid       512x512        8206
movie3.avi        26198402      0:30.0      450   15.00 cvid       512x512        6986
parkour.avi       46162950      0:44.9      674   15.00 cvid       512x512        8219
speed.avi         32250296      0:38.8      582   15.00 cvid       512x512        6650

files            : 8
bytes            : 295563076
frames           : 5850
runtime          : 397.5 s = 6 min 37.5 s
mean bitrate     : 5948 kbit/s

file           audio      format
bondage.avi    48000Hz    PCM 2ch 16bit 1536kbit/s cvid 24bpp handler 'cvid'
credits.avi    32000Hz    PCM 2ch 16bit 1024kbit/s cvid 24bpp handler 'cvid'
movie0.avi     32000Hz    PCM 2ch 16bit 1024kbit/s cvid 24bpp handler 'cvid'
movie1.avi     48000Hz    PCM 2ch 16bit 1536kbit/s cvid 24bpp handler 'cvid'
movie2.avi     48000Hz    PCM 2ch 16bit 1536kbit/s cvid 24bpp handler 'cvid'
movie3.avi     48000Hz    PCM 2ch 16bit 1536kbit/s cvid 24bpp handler 'cvid'
parkour.avi    48000Hz    PCM 2ch 16bit 1536kbit/s cvid 24bpp handler 'cvid'
speed.avi      48000Hz    PCM 2ch 16bit 1536kbit/s cvid 24bpp handler 'cvid'
```

**`cvid` is Cinepak.** Radius shipped it in 1991, for 386-class machines and
double-speed CD-ROM drives; it was the codec of *Myst* and the 3DO. This is a
game whose files were built in November 2007, running on Direct3D 9 with pixel
shader 3.0, and its video is compressed with a codec sixteen years older than
the build.

And the audio is not compressed at all. **PCM, 16-bit, stereo, 48 kHz** on six
of the eight files and 32 kHz on the other two.

```
$ python tools/avibytes.py _work/game/media/video
total audio bytes  : 65145808
total video bytes  : 230055516
total file bytes   : 295563076
audio share of AVIs: 22.041 %
container overhead : 361752 = 0.122 %
```

**22.041 % of the 295 MB of video on this disc is uncompressed sound.**
65,145,808 bytes of raw PCM inside AVI containers, on a disc whose 1,215 other
audio files are Ogg Vorbis at 116 kbit/s. The same project compressed 102
minutes of dialogue into 89 MB and shipped 6 minutes 37 of soundtrack as 65 MB
of raw samples.

Container overhead is 0.122 %, so essentially all of the rest is Cinepak
frames: 230,055,516 bytes for 5,850 frames — **39,326 bytes per frame**, or
578,756 bytes of video per second of runtime.

## 512 × 512

Every clip is 512 × 512. That is not a video resolution; no broadcast, no
camera and no editing suite produces square frames. It is a **power-of-two
texture size**, and it is what you get when the video is going to be uploaded
to the GPU as a texture and drawn on a quad. The engine's own log shows the
same reasoning being applied to a still image elsewhere:

```
10:28:21: D3D9 : ***** Dimensions altered by the render system
10:28:21: D3D9 : ***** Source image dimensions : 640x480
10:28:21: Texture: inventario.png: ... Internal format is PF_A8R8G8B8,1024x512x1
```

A 640 × 480 inventory screen becomes a 1024 × 512 texture. The video was cut
to 512 × 512 so that it would not have to be.

Which means the footage was resampled twice over: from a 4:3 broadcast frame
to a square one, and from 25 frames per second to 15 (or 12, for `movie0`).
Both operations destroy the evidence that *Grande Fratello*'s chapter 08 was
built on. There is no GOP structure in Cinepak, AVI carries no source time
code, and the frame rate is not a broadcast rate any more.

## What can still be said about where the footage came from

Less than on the previous disc, and this is the honest limit rather than a
failure of effort.

The one piece of container evidence that survives resampling is the **sample
rate**: 48 kHz on six of the eight. 48 kHz is the professional video rate —
DV, DigiBeta, Betacam SP through a digital desk. Consumer and CD audio is
44.1 kHz, and every one of the 1,215 Ogg files recorded for this game is
44.1 kHz:

```
$ python tools/audio.py _work/game/media/Sound --ogg
files      1215
mean rate  116039 bit/s
   (all 44100 Hz, 1 channel)
```

So the disc contains audio at two sample rates, cleanly separated by origin:
**44.1 kHz for everything recorded for the game, 48 kHz for six of the eight
video files**. That is consistent with the video having come off video-
production equipment and the voice work having been recorded to a computer.
It is consistent with it; it does not prove it, and there is no second
measurement here to make it more than consistent.

The two 32 kHz files are `credits.avi` and `movie0.avi`.

## The names

```
bondage.avi   credits.avi   movie0.avi   movie1.avi
movie2.avi    movie3.avi    parkour.avi  speed.avi
```

Four are numbered and four are titled. Two of the titles match minigame
directories on the same disc:

```
$ ls _work/game/media/materials/textures/MiniGame
Bus  Destruction  FastFourious  Game_over.png  Istruzioni  Parachute  Parkour  VillaFPS
```

`parkour.avi` and the `Parkour` minigame; `speed.avi` and `FastFourious`,
which also has a car — `gdata/MScene003/wiesmannGT.car` and its rigid-body
file, the only two files in `gdata` that are not a scene. `bondage.avi` has no
counterpart in the minigames.

`credits.avi` is 68,803,162 bytes, two minutes seventeen seconds, and the
largest single file the installer writes. It is also the only place on this
disc where a publisher, a distributor or a broadcaster could be named — every
text search of the other 2,439 files comes back empty
([chapter 03](03-two-installers-one-of-which-installs-nothing.md)). Reading it
would mean decoding Cinepak and then reading text off the decoded frames,
which is a decoder and an OCR pass, and this repository does not decode. So
the credits stay unread, and that is stated as a limit rather than left as an
absence.

## The comparison that the numbers make on their own

*Grande Fratello* — Trecision, 2003, a 255,955,451-byte disc — carried
**11 minutes 53 seconds** of footage from the television programme, 62 % of
its own disc.

*Lucignolo* — 7Th Sense, 2007, a 1,114,767,360-byte disc, four and a third
times the size — carries **6 minutes 37.5 seconds** of video, 13.841 % of the
tree it installs.

The later tie-in, on the bigger disc, has **56 %** as much video as the
earlier one. It also spends more bytes per second on it by a factor of about
forty, because it stores that video in a 1991 codec with uncompressed audio.

Both of those are divisions. Neither is an accusation, and the second one has
a plain technical reading available: Cinepak decodes cheaply and in software,
it was the safe choice for playing full-motion video into a texture on a 2007
laptop without shipping a codec, and the disc had room. Whether it was the
*right* choice is a question about watching it, which is somebody else's
measurement and not this one.
