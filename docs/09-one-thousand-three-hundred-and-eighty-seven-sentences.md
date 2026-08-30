# 09 — 1,387 sentences, 1,002 steps, and 102 minutes of voice

Everything the game says and everything it does is in plain text on this disc.
No container, no magic number, no obfuscation. This chapter counts it.

## The dialogue

`media/Sentence/sentence.ssd` is 242,072 bytes, the last file the installer
packed, and it is XML:

```xml
<sentenceChain name="Dialogo000" note="">
    <sentence id="Dialogo000-0" content="Ciao ragazzi... Oggi voglio che mi seguiate, voglio incontrare una persona... osservarla... e' una persona speciale" character="Lucignolo" next="Dialogo000-1" />
    ...
    <sentence id="Dialogo000-4" content="Ah dimenticavo... il suo nome e' Jack!" character="Lucignolo" next="null" />
</sentenceChain>
```

```
$ python tools/gamestats.py _work/game --dialogue
  sentenceChains        : 353
  sentences             : 1387
  words                 : 12798
  characters of text    : 76191
  distinct speakers     : 69
```

**353 chains, 1,387 lines, 12,798 words, 69 named speakers.** The distribution
is what a first-person adventure looks like:

```
   Jack                 790
   Eleonora              79
   Lucignolo             78
   Torto                 52
   Viviana               45
   Debora                33
   Ivan                  23
   ... 62 more, none above 20 ...
```

**Jack has 790 of the 1,387 lines — 56.96 %.** The show's presenter appears in
the game as a narrator, opening it by telling the audience that somebody wants
to work as an *inviato* — a field reporter — and that they will follow him.
The rest of the cast is one line each in a long tail.

## The voice recordings

```
$ python tools/audio.py _work/game/media/Sound --ogg
files      1215
bytes      89194854
duration   6149.31 s = 102 min 29.31 s
mean rate  116039 bit/s

-- encoder
   vendor    'Xiph.Org libVorbis I 20040629'            x1176
   vendor    'Xiph.Org libVorbis I 20020717'            x39
   comment   'Sony Ogg Vorbis 1.0 Final'                x4
```

**One hundred and two minutes and twenty-nine seconds**, in 1,215 mono
44.1 kHz Ogg Vorbis files at a mean 116 kbit/s. Three encoders appear: two
libVorbis builds two years apart, and four files carrying the comment
`Sony Ogg Vorbis 1.0 Final`, which is what Sound Forge writes.

The dialogue and the recordings can be joined, because the recordings are
named after the sentence ids:

```
$ python tools/gamestats.py _work/game --dialogue
  lines with a recording: 1127 = 81.3 %
  lines without         : 260
  recordings in SFX     : 1192
  recordings matching no line: 72
```

**81.3 % of the written dialogue is voiced.** 260 lines have no recording;
72 recordings are not lines. Whether the unvoiced 260 are silent in play or
were re-pointed elsewhere is a runtime question and out of scope; the count is
not.

Twenty of the 1,215 files are music, in `Sound/BG`, and `levels.db` says which
scene plays which:

```
$ cat _work/game/bin/release/levels.db
Scene000
MUSIC000
Scene001
MUSIC000
...
MScene005
MUSIC003
databaseEnd
```

48 scene/track pairs and a terminator, in 972 bytes of flat text. Ten distinct
tracks are named across the 48 scenes; twenty ship. `MUSIC005` through
`MUSIC007`, `MUSIC009` through `MUSIC011`, `MUSIC014` and `MUSIC015` are on
the disc and named by no level. `MUSIC014` is the largest music file at
7,248,810 bytes and is one of them.

Three pairs of audio files are byte-identical:

```
$ python tools/gamestats.py _work/game --audio
  byte-identical groups : 3 covering 6 files
    ['smashingCars20sec.ogg', 'SFX\\silence.ogg']
    ['BG\\MUSIC005.ogg', 'BG\\Scene013.ogg']
    ['SFX\\observe_auto1_0.ogg', 'SFX\\observe_auto_buttafuori.ogg']
```

`smashingCars20sec.ogg` is a byte-for-byte copy of `silence.ogg`: 2,774 bytes,
1.49 seconds, of nothing. `MUSIC005` and `Scene013` are the same track under
two names, and `levels.db` reaches it by the second name — which is why
`MUSIC005` appears in the unreferenced list above while its audio is in fact
played.

## The script language

The game's flow lives in `media/Interface/seq.sgi`, 167,147 bytes, also XML,
and it is a linked list:

```xml
<sequence id="MScene003" function="changeLevelToMiniGame" next="MScene003_1"/>
<sequence id="MScene003_1" function="changeScene" next="MScene003_2">
  <param value="MScene003" /><param value="entry_point" /><param value="entry_point" />
</sequence>
<sequence id="MScene003_2" function="StartMiniGame" next="NULL">
  <param value="FastFourious" />
</sequence>
```

```
$ python tools/gamestats.py _work/game --sequences
  steps                 : 1002
  distinct ids          : 997
  ids defined twice     : 5  ['DeboraHard2', 'comp_liberta03', 'jack_mod_tess01', 'takeFoto', 'takeFoto1']
  terminators (NULL)    : 372
  links to a missing id : 1  ['appuntamento_Ivan4']
  distinct verbs        : 49
```

**1,002 steps, 49 distinct verbs, 372 chains.** The vocabulary, in full order
of use:

```
   startSentenceChain  215     changeState         174     changeScene    124
   changeActorState     64     playSFX              57     moveAndStart    55
   playDialogueAnimation 45    startComics          38     dropFromInventory 25
   startCameraAnimation 23     addLocation          17     addToInventory  15
   addNotInScene        15     changeLevelToMiniGame 12    message         10
   showPDA               9     playerAnimation       9     playMovie        7
   StartMiniGame         6     reloadScene           6     blockMovement    6
   enableMovement        6     wantToSave            6     moveTo           5
   runAndStart           5     moveActors            5     changeDress      4
   teleportPlayer        4     null                  4     visibility       4
   moveActorsAndStart    3     credits               2     stopSFX          2
   executeScript         2     cantMix               2     photo            2
   playActorAnimation    2     setMainMenu           1     startInterfaceAnimation 1
   playSceneAnimation    1     takePDA               1     enableLuxFerent  1
   map                   1     borsetta              1     ATM              1
   blockPlayer           1     miniGameVilla         1     exitGame         1
```

It reads like a shooting script: change state, change scene, start a dialogue
chain, play a sound. `startComics` (38 uses) is the comic-strip cutscene;
`photo` (2) and `borsetta` (1, *handbag*) and `ATM` (1) and `map` (1) and
`showPDA` (9) are one-off verbs written for one puzzle each. Twenty-one of the
49 verbs are used once.

Two flaws are visible in the data and both are small: **five sequence ids are
defined twice**, and **one `next` pointer names an id that does not exist**
(`appuntamento_Ivan4`). 997 distinct ids over 1,002 steps.

All eight video files are reachable from this script exactly as one would
hope:

```
playMovie: parkour, movie2, movie0, movie1, speed, movie3, bondage
credits:   (twice, no parameter)
```

Seven `playMovie` calls covering the seven non-credits clips, one each, plus
two calls to `credits`. Nothing on this disc is video that nothing plays.

## Six minigames

```
$ ls _work/game/media/materials/textures/MiniGame
Bus  Destruction  FastFourious  Game_over.png  Istruzioni  Parachute  Parkour  VillaFPS
```

Five are launched by `StartMiniGame` — `FastFourious` (twice), `Destruction`,
`Parachute`, `Autobus`, `Parkour` — and the sixth, the first-person section
in the villa, has a verb of its own, `miniGameVilla`. Three of them run inside
ordinary scenes and three have dedicated `MScene` levels.

The instruction screens are six textures named `MScene001.DDS` through
`MScene006.DDS`, in `MiniGame/Istruzioni` alongside six numbered PNGs. There
are only five `MScene` directories in `gdata` and five in `levels.db`, so
`MScene006` is an instruction screen named for a level that does not exist;
it is referenced by `istruzioni.material` and `Istruzioni.overlay` and by
nothing else:

```
$ python tools/hunt.py _work/game --tokens MScene006
MScene006               3
      istruzioni.material +0x327
      istruzioni.material +0x387
      Istruzioni.overlay  +0xB0
```

The six instruction screens are 5,347,072 bytes, which is more than the other
six minigame texture directories put together (1,026,851).

## The scenes

```
$ python tools/gamestats.py _work/game --scenes
gdata files: 148 {'.xml': 50, '.osm': 48, '.zip': 48, '.car': 1, '.rb': 1}
scene dirs not exactly osm+zip+sceneini: 1
    MScene003 ['MScene003.osm', 'MScene003.zip', 'sceneini.xml', 'wiesmannGT.car', 'wiesmannGT.rb']
```

Forty-eight directories of exactly three files each — an oFusion scene, a
resource archive, and a per-scene `sceneini.xml` — plus `actors.xml`,
`overlays.xml`, and the driving minigame's car and rigid body. 144 + 2 + 2 =
**148**, and the accounting closes.

Every scene named in `levels.db` is present and every directory present is
named in `levels.db`. There is no scene on this disc that the level database
does not know about, and none it asks for and does not get.

`actors.xml` holds **108 actors** with 165 states between them and 83 script
calls. `characters.ssd` maps **51 mesh names onto 35 display names** — several
characters have a mesh per costume; `Debora` has three, `Eleonora` five, and
the protagonist `Jack` four including `Mainrapper`. Of the 69 speakers in the
dialogue, **32 have a mesh mapping and 37 do not**, which is what you would
expect when two thirds of the cast are passers-by with one line.

`gdata/overlays.xml`, which the executable loads by name and for which there
is a whole vocabulary in the binary — `overlayElementGroup`, `statesGroup`,
`propertyGroup` — is **649 bytes and twenty-one lines**, and defines exactly
one interactive 2D element: a wardrobe door on `Scene001` whose only state
starts the dialogue chain `non_ho_vestiti`, *I have no clothes*. One hotspot,
on one scene out of forty-eight.

## Nothing is hidden

The previous disc kept 2,212 Targa files under a one-byte XOR whose key was
the file length, and finding it took a chapter. The experiment costs one
command here and it comes back empty:

```
$ python tools/zob.py _work/game/media --scan
files examined            0
key accepted by both checks 0
```

Nothing on this disc looks like an obfuscated image, because nothing on this
disc is obfuscated. Checked directly, across the whole payload and inside all
55 archives:

```
$ python tools/gamestats.py _work/game --images
  checked               : 1609
      .dds ok        1453
      .jpg ok          57
      .png ok          98
      .tga ok           1
  magic disagreeing with the extension : 0
```

**1,609 images, 1,609 correct magic numbers, zero exceptions.** DDS is DDS,
PNG is PNG, JPEG is JPEG. The same is true of the logic: `.sgi` and `.ssd` are
private extensions on public XML, and `levels.db` is a `.db` that is a text
file with one field per line.

## Five things it asks for that are not there

The executable names its data files as relative paths, and `refcheck.py`
resolves them case-insensitively — the binary writes `..\..\media\sound\` in
lower case where the directory is `media/Sound`, and treating that as a
missing file would be reading a missing shift key as a defect.

```
$ python tools/refcheck.py notes/strings-game.txt _work/game/bin/release
  ..\..\media\Sound\camera.ogg                       ABSENT
  ..\..\media\interface\mail.sgi                     ABSENT
  ..\..\media\interface\phonebook.sgi                ABSENT
  ..\..\media\interface\web.sgi                      ABSENT
  ..\..\media\sound\Footsteps.wav                    ABSENT

referenced paths : 28
present          : 23
absent           : 5
```

Twenty-eight paths named, twenty-three on the disc. The five that are not:
a camera shutter sound for a game whose verb list includes `photo`; a WAV of
footsteps, alongside the two Ogg footstep loops that *are* present; and three
of the PDA's panels — mail, web and phonebook — where `pda.sgi`, `seq.sgi`,
`interface.sgi` and `interactions.sgi` are all present and correct.

What happens when the game asks for them is a runtime question. That five of
twenty-eight named paths are not on the disc is not.
