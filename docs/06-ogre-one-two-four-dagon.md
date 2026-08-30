# 06 — OGRE 1.2.4 "Dagon", and the log that came with it

The engine question had a long list of candidates: a commercial engine, an
in-house engine, or one of the point-and-click runtimes that were plausible for
an Italian adventure game in 2007 — Adventure Game Studio, Wintermute,
Visionaire, Director. It is none of those. It is a 3D engine, it is open
source, and the disc says its version number out loud because the developers
shipped their own log file.

## The stack

```
$ python tools/inno.py _work/iso/Installer/Lucignolo.exe --files | grep bin
      512000  2007-06-13 16:18:30  {app}\bin\release\audiere.dll
     1523712  2007-06-13 16:18:32  {app}\bin\release\CEGUIBase.dll
      172032  2007-06-13 16:18:30  {app}\bin\release\CEGUIFalagardBase.dll
      249856  2007-06-13 16:18:32  {app}\bin\release\CEGUITaharezLook.dll
      286720  2007-06-13 16:18:32  {app}\bin\release\CEGUIWindowsLook.dll
     1683456  2007-06-13 16:18:32  {app}\bin\release\cg.dll
          78  2007-06-13 16:18:30  {app}\bin\release\Crash.log
      757760  2007-06-13 16:18:32  {app}\bin\release\DevIL.dll
       61440  2007-06-13 16:18:32  {app}\bin\release\ILU.dll
       13312  2007-06-13 16:18:30  {app}\bin\release\ILUT.dll
      492032  2007-11-21 22:27:52  {app}\bin\release\Lucignolo.exe
      446464  2006-05-24 20:32:36  {app}\bin\release\Newton.dll
       35192  2007-06-13 16:18:32  {app}\bin\release\Ogre.log
       49152  2007-06-13 16:18:32  {app}\bin\release\OgreGUIRenderer.dll
     2693632  2007-06-13 16:18:32  {app}\bin\release\OgreMain.dll
      368640  2007-05-11 08:41:34  {app}\bin\release\OgrePlatform.dll
      364544  2007-05-11 08:41:34  {app}\bin\release\OgrePlatform.dll.backup
      147456  2007-06-13 16:18:30  {app}\bin\release\Plugin_BSPSceneManager.dll
       36864  2007-06-13 16:18:32  {app}\bin\release\Plugin_CgProgramManager.dll
      200704  2007-06-13 16:18:30  {app}\bin\release\Plugin_OctreeSceneManager.dll
       97792  2007-06-13 16:18:30  {app}\bin\release\Plugin_ParticleFX.dll
     1191936  2007-06-13 16:18:32  {app}\bin\release\RenderSystem_Direct3D9.dll
      479232  2007-06-13 16:18:30  {app}\bin\release\RenderSystem_GL.dll
       55808  2007-06-13 16:18:30  {app}\bin\release\zlib1.dll
         413  2007-06-13 16:18:30  {app}\bin\release\ogre.cfg
         330  2007-08-04 16:19:28  {app}\bin\release\media.cfg
         273  2007-08-04 17:04:18  {app}\bin\release\Plugins.cfg
         842  2007-08-09 17:58:50  {app}\bin\release\resources.cfg
         972  2007-11-21 10:09:28  {app}\bin\release\levels.db
```

Twenty-nine files, 11,922,644 bytes, **0.845 % of what gets installed**.

- **OGRE** — `OgreMain.dll`, `OgrePlatform.dll`, four plugins, two render
  systems. An open-source 3D rendering engine.
- **Newton Game Dynamics** — `Newton.dll`, dated **24 May 2006** and the
  oldest file in the payload by eleven months.
- **CEGUI** — four DLLs plus `OgreGUIRenderer.dll`, the bridge between them.
- **NVIDIA Cg** — `cg.dll` and `Plugin_CgProgramManager.dll`, for shaders.
- **DevIL** — `DevIL.dll`, `ILU.dll`, `ILUT.dll`, image loading.
- **Audiere** — `audiere.dll`, audio. Not FMOD; see
  [chapter 10](10-four-italian-discs-and-nothing-at-all.md), where that turns
  out to matter.

Twenty-one of the twenty-nine share the timestamp **2007-06-13 16:18:30** or
`:32`. That is one copy operation: a pre-built middleware bundle dropped into
the project on a Wednesday afternoon in June and never touched again. The four
`.cfg` files and `levels.db` were edited later, in August and November.

`OgrePlatform.dll.backup` is on the disc too — 364,544 bytes, a developer's
backup copy of a DLL, shipped to customers.

## The version, from a log file that should not be there

```
$ head -60 _work/game/bin/release/Ogre.log
10:28:09: DevIL version: Developer's Image Library (DevIL) 1.6.7 Oct 28 2005
10:28:10: *-*-* OGRE Initialising
10:28:10: *-*-* Version 1.2.4 (Dagon)
```

**OGRE 1.2.4, codename Dagon**, and DevIL 1.6.7 from October 2005. Neither
number had to be inferred from binary sizes or export tables: the game shipped
a 35,192-byte, 475-line startup log from somebody's development machine, and
the log says so.

It says considerably more than that.

```
10:28:10: Added resource location 'D:/VGData' of type 'FileSystem' to resource group 'Bootstrap'
10:28:10: D3D9 : RenderSystem Option: Rendering Device = ATI Mobility Radeon X1600
10:28:13: D3D9RenderSystem::createRenderWindow "OGRE Render Window", 1024x768 fullscreen
10:28:14:  * Max vertex program version: vs_3_0
10:28:14:  * Max fragment program version: ps_3_0
10:29:12: Render Target 'OGRE Render Window' Average FPS: 65.6577 Best FPS: 93.8124 Worst FPS: 49.6032
```

A 74-second session on a laptop with an ATI Mobility Radeon X1600, at
1024 × 768, averaging 65.7 frames per second, reading assets from a directory
called `D:/VGData` that exists only on that machine. The log ends with a clean
shutdown, so it is a working run and not a crash dump.

`ogre.cfg`, which is the file OGRE writes when you pick options in its
configuration dialog, shipped with the same machine's answers still in it:

```
$ cat _work/game/bin/release/ogre.cfg
Render System=Direct3D9 Rendering Subsystem
[Direct3D9 Rendering Subsystem]
Rendering Device=ATI Mobility Radeon X1600
Full Screen=No
Video Mode=1024 x 768 @ 32-bit colour
Anti aliasing=Level 2
```

`Crash.log` shipped as well. It is 78 bytes and contains two lines about a
parsing pass that started and ended in the same second.

And `resources.cfg` still carries the developer's path, one character away
from being active:

```
[Bootstrap]
Zip=../../media/packs/OgreCore.zip
#FileSystem=D:/VGData
```

Commented out in the file that shipped; **not** commented out in the log,
where `D:/VGData` is mounted. The log is therefore older than the config, and
the two together date the moment somebody remembered to comment the line out.

## CEGUI ships and is never loaded

The five CEGUI files are 2,281,472 bytes — **19.14 % of `bin/release`**. The
game does not use them.

```
$ python tools/pe.py _work/game/bin/release/Lucignolo.exe
imports: 8 DLLs
  OgreMain.dll          247 functions
  audiere.dll             3 functions
  Newton.dll             77 functions
  KERNEL32.dll           12 functions
  USER32.dll              2 functions
  ole32.dll               4 functions
  MSVCP71.dll            63 functions
  MSVCR71.dll            60 functions
  total imported functions: 468
```

No CEGUI in the import table. Not in the plugin list either:

```
$ cat _work/game/bin/release/Plugins.cfg
Plugin=RenderSystem_Direct3D9
Plugin=RenderSystem_GL
Plugin=Plugin_ParticleFX
#Plugin=Plugin_BSPSceneManager
#Plugin=Plugin_OctreeSceneManager
Plugin=Plugin_CgProgramManager
```

Not in the log:

```
$ grep -ci cegui _work/game/bin/release/Ogre.log
0
```

Not in the executable's strings:

```
$ grep -ic cegui notes/strings-game.txt
0
```

Four independent places where a CEGUI dependency would show, and it is in none
of them. What the game uses instead is OGRE's own overlay system —
`GUI.material`, `GuiButton.material`, `GUIInventory.material`,
`GuiMainMenu.material`, `GUIPC.overlay`, and 83 `.overlay` files, all of which
appear in the log being parsed. The 22 files in `media/gui` (346,288 bytes)
are largely the CEGUI schema and skin files that go with the DLLs.

Two plugins are in the same position: `Plugin_BSPSceneManager` and
`Plugin_OctreeSceneManager` ship, are commented out of `Plugins.cfg`, and are
loaded in the log — so they were in use when the log was made and were
switched off afterwards.

This is a statement about what the shipped configuration loads. It is not a
statement about the game failing, or being slower, or the user noticing; that
would require running it, which this repository does not do.

## The twenty minutes in which the engine was built

`timeline.py`, carried over from the previous disc, puts every dated stamp on
this one into a single ordered list. The COFF timestamps of the middleware
turn it into a history of the project's dependencies:

```
$ python tools/timeline.py --iso "Lucignolo Il Videogioco.iso" \
      --pe-dir _work/game/bin/release _work/iso
local time (UTC+1)     source          what
2003-11-18 01:29:04    PE link         zlib1.dll
2005-10-29 02:43:51    PE link         DevIL.dll
2005-10-29 02:43:56    PE link         ILU.dll                  (+5 s)
2005-10-29 02:44:02    PE link         ILUT.dll                 (+6 s)
2006-02-14 05:58:02    PE link         audiere.dll
2006-03-10 05:53:20    PE link         cg.dll
2006-03-11 14:50:40    PE link         CEGUIBase.dll
2006-03-11 14:50:52    PE link         CEGUITaharezLook.dll     (+12 s)
2006-03-11 14:50:56    PE link         CEGUIFalagardBase.dll    (+4 s)
2006-03-11 14:50:58    PE link         CEGUIWindowsLook.dll     (+2 s)
2006-05-25 05:32:36    PE link         Newton.dll
2006-11-12 11:44:56    PE link         OgreMain.dll
2006-11-12 11:55:01    PE link         Plugin_BSPSceneManager.dll        (+10 min)
2006-11-12 11:55:36    PE link         Plugin_CgProgramManager.dll       (+35 s)
2006-11-12 11:56:14    PE link         Plugin_OctreeSceneManager.dll     (+38 s)
2006-11-12 11:57:14    PE link         Plugin_ParticleFX.dll             (+60 s)
2006-11-12 11:59:27    PE link         OgreGUIRenderer.dll               (+2 min)
2006-11-12 12:00:27    PE link         RenderSystem_Direct3D9.dll        (+60 s)
2006-11-12 12:03:16    PE link         RenderSystem_GL.dll               (+3 min)
2006-11-12 12:05:49    PE link         OgrePlatform.dll                  (+3 min)
2006-11-12 12:05:49    PE link         OgrePlatform.dll.backup
2007-11-21 22:27:53    PE link         Lucignolo.exe
```

Three groups, each linked in one sitting: the three DevIL libraries in eleven
seconds, the four CEGUI libraries in eighteen, and **the whole of OGRE — the
core, four plugins, the GUI renderer, both render systems and the platform
DLL — in twenty minutes and fifty-three seconds** on 12 November 2006. That is
somebody building OGRE 1.2.4 from source, once, on their own machine. The
timestamps are Microsoft's linker's, so they are UTC and they need no
interpretation; `timeline.py` prints both.

The engine build predates the game's own link by **374 days**.

## One bitmap, one dialog

`OgrePlatform.dll` is the DLL that puts up OGRE's configuration dialog — the
one with the OGRE logo, the render-system dropdown, and the option list that
`ogre.cfg` remembers. There are two copies of it on the disc: the DLL, 368,640
bytes, and `OgrePlatform.dll.backup`, 364,544.

They share a COFF timestamp, a Rich header (XOR key `0xEF482DD9`), an import
table, and byte-for-byte identical `.text`, `.rdata` and `.data` sections.
Everything that differs is in `.rsrc`:

```
$ python tools/rsrc.py _work/game/bin/release/OgrePlatform.dll \
                      _work/game/bin/release/OgrePlatform.dll.backup
file        : OgrePlatform.dll            size 368640
  BITMAP         leaves=1    bytes=315280
  ICON           leaves=1    bytes=296
  DIALOG         leaves=2    bytes=1512
  GROUP_ICON     leaves=1    bytes=20
file        : OgrePlatform.dll.backup     size 364544
  BITMAP         leaves=1    bytes=312952
  ICON           leaves=1    bytes=296
  DIALOG         leaves=2    bytes=1494
  GROUP_ICON     leaves=1    bytes=20
```

One bitmap resource, 2,328 bytes larger in the shipped DLL, and two dialog
templates 18 bytes larger. **The entire customisation of a nine-library
middleware stack is a replacement picture in a configuration dialog and a
slightly longer piece of dialog text** — and the original is on the disc,
beside it, under a name ending in `.backup`.

(These two are among the 22 PE files affected by Inno's call-instruction
filter — see [open questions](11-open-questions.md) — so the resource
*contents* are not trustworthy to the byte. The directory structure and the
lengths in it come from fields the filter does not touch, and `rsrc.py` says
so in its own docstring.)

## How much of the media is the SDK's

The first guess on seeing `Example_BumpMapping.cg`, `OceanDemoCegui.config`,
`CompositorDemo.layout` and `ogrehead.mesh` in a shipping product is that the
developers dumped the OGRE sample media into the build and left it. They did.
The interesting part is how little that is worth in bytes.

`stock.py` writes its definition down before it counts — the seven demo packs
named by `resources.cfg`, the deferred-shading demo directory, the seven
sample meshes named and commented out in `media.cfg`, and a list of demo name
prefixes — and it counts conservatively on purpose:

```
$ python tools/stock.py _work/game/media
files                 : 2263
bytes                 : 612672400

                         files          bytes   % files   % bytes
SDK sample content         106        4371204    4.684%    0.713%
   demo name                50         461318
   media.cfg mesh            2        1507241
   sdk directory            54        2402645
the game's own            2157      608301196   95.316%   99.287%
```

**106 files and 4,371,204 bytes: 4.684 % of the files and 0.713 % of the
bytes.** The samples are there, they are visible, and they are seven tenths of
one per cent. `ogrehead.mesh` alone — 1,369,358 bytes — is a third of the
total, which means the whole rest of the OGRE demo suite on this disc is
smaller than three megabytes.

This was the conclusion this session went in expecting to be able to quantify
as waste, and the number says it is not waste on any scale that matters. It is
recorded here because it was the measurement that most changed what this
chapter was going to say.

## The architecture, and it is all XML

The game keeps its logic in files with private extensions and no private
formats:

```
$ for f in media/Interface/*.sgi media/Sentence/*.ssd; do head -c 16 $f; done
interactions.sgi   2546  <?xml version="1
interface.sgi     37787  <?xml version="1
pda.sgi            1415  <?xml version="1
seq.sgi          167147  <?xml version="1
characters.ssd     2816  <?xml version="1
sentence.ssd     242072  <?xml version="1
```

`.sgi` and `.ssd` are XML. So are `gdata/actors.xml`, `gdata/overlays.xml`, and
the forty-eight `sceneini.xml`. There is no proprietary container on this disc,
no magic number to reverse, and nothing obfuscated — a point
[chapter 09](09-one-thousand-three-hundred-and-eighty-seven-sentences.md)
makes with the images as well.

The executable names the vocabulary:

```
$ python tools/strdump.py _work/game/bin/release/Lucignolo.exe --min 6
00062240  observable
0006224C  interactive
000624D0  script
000624D8  scriptGroup
000624E4  property
000624F0  propertyGroup
00062500  pathNode
0006250C  pathNodes
00062520  statesGroup
000626E0  interaction
00062710  entityGroup
0006271C  lightGroup
00062728  cameraGroup
00062734  overlayElementGroup
00062778  sentence
00062784  sentenceChain
00062850  convex_hull
0006285C  chamfer_cylinder
00062878  capsule
000628A0  primitive
000628C0  rigid_body
00062907  ?walkable
0006291C  Pointer/Shoes
0006292C  Pointer/Hand
00062B60  [script] ChangeScene
00062B78  [script] Starting MiniGame
```

A scene is a set of entities, lights, cameras and overlay elements; an actor
or an overlay element has a `statesGroup` of named states; each state carries a
`propertyGroup` (`visible`, `interactive`, `observable`) and a `scriptGroup`
naming functions with parameters. `convex_hull`, `capsule`,
`chamfer_cylinder` and `rigid_body` are Newton's collision primitives.
`Pointer/Shoes` and `Pointer/Hand` are the walk and use cursors of every
point-and-click ever made.

Here is one state, from `gdata/actors.xml`:

```xml
<actor name="debora">
<statesGroup>
<state name="Actors/debora/aiuto">
<scriptGroup>
<script name="moveAndStart">
<param value="interaction_debora" />
<param value="Debora_aiuto_out" />
<param value="direction_debora" />
</script>
</scriptGroup>
<propertyGroup>
<property name="interactive"><param value="true" /></property>
<property name="visible"><param value="true" /></property>
</propertyGroup>
</state>
```

It is worth setting against the previous disc. *Grande Fratello* put its game
logic in a stack virtual machine compiled into its executable, with reserved
words `AZIONE`, `IMPREVISTO` and `PROB`, and it took a chapter to recover the
language. This one put its game logic in XML with a DOM parser and shipped it
in plain text. Two Italian television tie-ins four years apart, and the later
one is the one you can read in a text editor.

## One executable, three sections

```
$ python tools/pe.py _work/game/bin/release/Lucignolo.exe
size                : 492032 bytes
COFF timestamp      : 1195680473  2007-11-21 21:27:53 UTC
linker version      : 7.10
VS_VERSIONINFO      : ABSENT
Rich header         : present, XOR key 0x344D7276
section         vaddr      vsize     rawoff    rawsize  entropy
.text      0x00001000     395499 0x00000400     395776    6.197
.rdata     0x00062000      91064 0x00060E00      91136    5.258
.data      0x00079000      10440 0x00077200       4096    4.672
sum of raw section sizes: 491008 of 492032 file bytes (99.79 %)
bytes after the last section: 0
```

Linker 7.10 is Visual C++ .NET 2003, which the `MSVCP71.dll` and `MSVCR71.dll`
imports confirm independently. No packer, no overlay, no version resource —
so the game binary carries no company name, no copyright and no product
version. Entropy 6.197 in `.text`: ordinary compiled code.

395,499 bytes of code. One source path survives in it:

```
00061828  \Code\Lucignolo\src\OgreOSMScene.cpp
```

`OSMScene` — the class that loads `.osm` files, which are **oFusion** scenes,
the exporter that took a 3ds Max scene into OGRE. Forty-eight of them ship,
55,296,596 bytes, one per level.
