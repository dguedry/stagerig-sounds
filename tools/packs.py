"""What goes in each pack: (library, its folder in the pack, the programs to offer).

A program is (file in the library, the name StageRig shows, trim[, keys]). The name is
what a player reads, and StageRig sorts it into a kind by its words ("Piano",
"Organ", "Bass"); "Name - Style" groups styles under one instrument. trim=True
skips the silence some samples start with (added as offset=, the audio is
untouched); 'even' and 'even short' (for short notes) also set each note's level, start and tuning (even.py). keys moves notes: {old key: new key}."""

LIBS = '~/WIP/stagerig-sounds/libraries'
VCSL = '~/Downloads/VCSL-1.2.2-RC'

# Every library: where it came from, who made it, its licence, and the
# credit the licence asks for.
CREDITS = {
    'accurate': ('Accurate-Salamander Grand Piano v6.2e', 'Alexander Holm (Salamander Grand Piano); remastered and retuned by C. Yamauchi',
                 'CC BY 3.0', 'https://www.ir.isas.jaxa.jp/~cyamauch/AccurateSalamander/'),
    'kw':       ('Upright Piano KW', 'FreePats', 'CC0 1.0', 'https://freepats.zenvoid.org/Piano/acoustic-grand-piano.html'),
    'fb':       ('Old Piano FB', 'FreePats', 'CC0 1.0', 'https://freepats.zenvoid.org/Piano/honky-tonk-piano.html'),
    'jrhodes':  ('jRhodes3d', 'Jeff Learman', 'CC BY 4.0 (samples), CC0 (SFZ files)', 'https://github.com/sfzinstruments/jlearman.jRhodes3d'),
    'sullivan': ('E-Pianos (CP80, Pianet T, Wurlitzer EP200)', 'Greg Sullivan; SFZ mapping by kinwie', 'CC BY 3.0', 'https://github.com/sfzinstruments/GregSullivan.E-Pianos'),
    'fm':       ('FM Piano 1', 'FreePats', 'CC0 1.0', 'https://freepats.zenvoid.org/ElectricPiano/synthesized-piano.html'),
    'bbb':      ('Black And Blue Basses', 'Karoryfer Samples', 'CC0 1.0', 'https://github.com/sfzinstruments/karoryfer.black-and-blue-basses'),
    'meat':     ('Meatbass', 'Karoryfer Samples', 'CC0 1.0', 'https://github.com/sfzinstruments/karoryfer.meatbass'),
    'bgg':      ('Black And Green Guitars', 'Karoryfer Samples', 'CC0 1.0', 'https://github.com/sfzinstruments/karoryfer.black-and-green-guitars'),
    'sax':      ('Weresax', 'Karoryfer Samples', 'CC0 1.0', 'https://github.com/sfzinstruments/karoryfer.weresax'),
    'rusty':    ('Big Rusty Drums', 'Karoryfer Samples', 'CC0 1.0', 'https://github.com/sfzinstruments/karoryfer.big-rusty-drums'),
    'muldjord': ('MuldjordKit', 'Lars Muldjord / DrumGizmo; SFZ by FreePats', 'CC BY 4.0',
                 'https://drumgizmo.org/wiki/doku.php?id=kits:muldjordkit  (credit: "Drum samples provided by DrumGizmo.org")'),
    'vsco':     ('VSCO 2 Community Edition', 'Versilian Studios', 'CC0 1.0', 'https://versilian-studios.com/vsco-community/'),
    'vcsl':     ('VCSL (Versilian Community Sample Library)', 'Versilian Studios', 'CC0 1.0', 'https://github.com/sgossner/VCSL'),
    'accordion': ('Button Accordion HN', 'Jeff Stauffer; FreePats', 'CC0 1.0', 'https://freepats.zenvoid.org/Organ/accordion.html'),
    'mtgsax':   ('MTG Solo Saxophones', 'Music Technology Group, Universitat Pompeu Fabra (samples on freesound.org); SFZ by kinwie',
                 'CC BY 4.0', 'https://github.com/sfzinstruments/MTG.SoloSax'),
    'bear':     ('Bear Sax', 'Karoryfer Samples', 'CC0 1.0', 'https://github.com/sfzinstruments/karoryfer.bear-sax'),
    'martin':   ('Acoustic Guitar from the Discord SFZ GM Bank (2017 Martin HD28)', 'Jeff Learman, for kinwie\'s Discord SFZ GM Bank',
                 'CC0 1.0', 'https://github.com/sfzinstruments/Discord-SFZ-GM-Bank'),
    'nylon':    ('Spanish Classical Guitar', 'FreePats (roberto@zenvoid.org)', 'CC0 1.0', 'https://freepats.zenvoid.org/Guitar/acoustic-guitar.html'),
    'headroom': ('Headroom Piano (Yamaha C3)', 'Bengt Nilsson; SFZ mapping by kinwie', 'CC BY 4.0',
                 'https://github.com/sfzinstruments/BengtNilsson.HeadroomPiano'),
    'naked':    ('Naked Drums', 'Wilkinson Audio; SFZ by kinwie', 'CC BY 4.0', 'https://github.com/sfzinstruments/WilkinsonAudio.NakedDrums'),
    'swirly':   ('Swirly Drums', 'Karoryfer Samples', 'CC0 1.0', 'https://github.com/sfzinstruments/karoryfer.swirly-drums'),
    'dm':       ('Drum Machines: two sets of 808 drum hits from Freesound', 'Karman_Lyne (a Roland TR-08) and Uberproduktion', 'CC0 1.0',
                 'https://freesound.org/people/Karman_Lyne/packs/29226/ and https://freesound.org/people/Uberproduktion/packs/25700/'),
    'shiny':    ('Shinyguitar', 'Karoryfer Samples; an archtop guitar played and mapped by D. Smolken', 'CC0 1.0',
                 'https://github.com/sfzinstruments/karoryfer.shinyguitar'),
    'smolken':  ('Double bass (a 1958 Otto Rubner)', 'D. Smolken', 'CC0 1.0', 'https://github.com/sfzinstruments/dsmolken.double-bass'),
    'steeldrum': ('jSteelDrum', 'Jeff Learman', 'The Unlicense (public domain)', 'https://github.com/sfzinstruments/jlearman.SteelDrum'),
    'ukulele':  ('Ukulele (a Flight tenor ukulele)', 'FreePats', 'CC0 1.0', 'https://freepats.zenvoid.org/GuitarFamily/ukulele.html'),
    'bagpipe':  ('Bagpipe (in G, by Remy Dubois and Olle Geris)', 'Gilles Sadowski; FreePats', 'CC0 1.0', 'https://freepats.zenvoid.org/Ethnic/bagpipe.html'),
    'ganjo':    ('ganjo (a six-string guitar banjo)', 'itsclipping', 'CC0 1.0', 'https://github.com/sfzinstruments/ganjo'),
    'choir':    ('epic-choir v1.0, made from VocalSet', 'thepok; the singers of VocalSet (Wilkins, Seetharaman, Wahl, Pardo 2018)', 'CC BY 4.0',
                 'https://github.com/thepok/epic-choir  (credit: "Choir samples derived from VocalSet (Wilkins, Seetharaman, Wahl, Pardo 2018), '
                 'CC BY 4.0, https://doi.org/10.5281/zenodo.1442513")'),
    'scc':      ('SCC Expressive Strings 1.0', 'S. Christian Collins (www.schristiancollins.com), from samples in free SoundFont banks',
                 '"Use at your own risk": its maker found no licence with the samples (its readme.txt says more)',
                 'https://www.schristiancollins.com/orchestral'),
    'sfx':      ('Sound Effects, from free-sfx-library and Freesound', 'Wyzowl, Soundza, Maximilian Feix, Ben Burnes, Kenney, The Motion Monkey, Team Forbidden, garsipal, Fugue State Audio, Code for FUKUI, the '
                 'recordists of the Crowds on Freesound and the '
                 'makers of the packs in the lavender.pet CC0 collection (Sources.txt names who made each recording); free-sfx-library was gathered by Robj1925',
                 'CC0 1.0, public domain or the Unlicense, each recording as Sources.txt says', 'https://github.com/Robj1925/free-sfx-library'),
    'bigcat':   ('Karoryfer x bigcat cello', 'Karoryfer Samples and bigcat instruments; played by Kamila Borowiak', 'CC0 1.0',
                 'https://github.com/sfzinstruments/karoryfer-bigcat.cello'),
}

# MuldjordKit comes mapped from C3 up; these put each drum on its General
# MIDI key, where drum pads and drum patterns expect it.
GM_MULDJORD = {48: 36, 49: 35, 50: 38, 51: 40, 52: 42, 53: 46, 54: 51, 55: 53, 56: 59, 57: 34,
               58: 49, 59: 57, 60: 52, 61: 50, 62: 47, 63: 43, 64: 41, 65: 37, 66: 31}

# Libraries shipped as WAV whose recordings the pack carries as FLAC (lossless),
# to keep the pack's zip under GitHub's 2 GB a file. Looped WAVs stay WAV.
TO_FLAC = {'swirly', 'shiny', 'smolken', 'choir'}

# Files the build adds to a library before it builds
# (path in the library: its text, or the file to copy).
from percussion import kit_sfz
CHOIR = lambda vowel: ('// StageRig Sounds: the four sections of epic-choir together, each in its own range\n' +
                       ''.join('#include "%s_%s.sfz"\n' % (p, vowel) for p in 'SATB'))
from pathlib import Path
_HERE, _HIGH = Path(__file__).resolve().parent, Path(LIBS).expanduser() / 'iowa-trumpet/high'
_HELD = Path(LIBS).expanduser() / 'iowa-trumpet/held'      # made by trumpet-slurred/make-held-notes.py
_HITS = Path(LIBS).expanduser() / 'orchestra-hit'          # made by orchestra-hit/make.py
HITS = ('Orchestra Hit', 'Orchestra Hit - Major', 'Orchestra Hit - Open', 'Orchestra Hit - Petrushka')
ADD = {
    'vsco': {'Trumpet - Slurred.sfz': _HERE / 'trumpet-slurred/Trumpet - Slurred.sfz',
             **{'Brass/Trumpet/high/Trumpet %d %s.wav' % (k, d): _HIGH / ('Trumpet %d %s.wav' % (k, d)) for k in range(85, 97) for d in ('mf', 'ff')},
             **{'Brass/Trumpet/held/' + p.name: p for p in sorted(_HELD.glob('*.wav'))},
             **{h + '.sfz': _HERE / 'orchestra-hit' / (h + '.sfz') for h in HITS},
             **{'Hits/' + p.name: p for p in sorted(_HITS.glob('*.flac'))}},
    'choir': {'Choir Aahs.sfz': CHOIR('ah'), 'Choir Oohs.sfz': CHOIR('oo'), 'Choir Ohs.sfz': CHOIR('oh')},
    'vcsl': {'StageRig Percussion Kit.sfz': kit_sfz(VCSL)},
    'shiny': {'Programs/stagerig.sfz': '// StageRig Sounds: the sample folder the Sforzando bank file sets, then the program\n'
                                       '#define $sample_dir ../Samples\n#include "main.sfz"\n'},
}

# Libraries put together here, not shipped by a maker: their note below is always in CREDITS.txt,
# and their licenses folder goes into the pack.
OURS = {'sfx', 'dm'}

# What a pack's CREDITS.txt says was added to a library, beyond the usual changes.
NOTES = {
    'dm': 'this library was put together for StageRig by tools/drum-machines/make.py, which laid the sixteen voices of each set out on\n'
          'the General MIDI drum keys. The recordings are Freesound\'s Ogg Vorbis previews, unchanged; Sources.txt names each one.',
    'sfx': 'this library was put together for StageRig by tools/sound-effects (fetch.py, make.py), which\n'
           'chose about 440 of free-sfx-library\'s recordings, and 22 crowds from Freesound, and wrote the fourteen programs. The recordings are\n'
           'stored as FLAC (the WAVs bit for bit, the Ogg Vorbis ones as they decode; the Crowds stay Ogg Vorbis)\n'
           'and renamed by key and\n'
           'what they are; none is edited. Each program sets its sounds\' levels, skips the silence a file\n'
           'starts with, and makes the ambiences go round while a key is held. Keys.txt says what is on\n'
           'each key, Sources.txt where each recording came from, and licenses/ holds the licence texts.',
    'vsco': 'Trumpet - Slurred.sfz is added: the same trumpet, evened out in loudness, with notes\n'
            'slurred when a key is pressed while another is held. Its notes above C6 are\n'
            'from the University of Iowa Electronic Music Studios, free to use for any project\n'
            '(https://theremin.music.uiowa.edu/MIS.html): C#6 and D6 are its recordings, the notes\n'
            'above them are made from its D6. A held note keeps its level: the recordings it plays\n'
            '(Brass/Trumpet/held) are those of both, with the fade of the breath taken out and a sustain loop.\n'
            'Orchestra Hit.sfz and its Major, Open and Petrushka kin are added, with their recordings (Hits):\n'
            'one stab of the whole orchestra for every key, mixed from this library\'s short strings and brass,\n'
            'timpani, bassoon, flute and piccolo by tools/orchestra-hit/make.py. The chords are our own.',
    'choir': 'Choir Aahs.sfz, Choir Oohs.sfz and Choir Ohs.sfz are added: each includes the soprano, alto,\n'
             'tenor and bass programs of one vowel, so the four sections play together.',
    'vcsl': 'StageRig Percussion Kit.sfz is added (made by tools/percussion.py): VCSL\'s hand percussion,\n'
            'each sound copied from its own program onto its General MIDI percussion key.',
    'shiny': 'Programs/stagerig.sfz is added: it sets the sample folder, which Sforzando takes\n'
             'from the bank file (Shinyguitar.bank.xml), and loads main.sfz.',
}

L = LIBS + '/'
PACKS = [
  ('StageRig Pianos', [
    ('accurate', L + 'accurate-salamander/x', 'Accurate-Salamander Grand Piano', [
        ('sfz_live/Accurate-SalamanderGrandPiano_flat.Recommended.sfz', 'Grand Piano', False),
        ('sfz_live/Accurate-SalamanderGrandPiano_treble1.5db.sfz', 'Bright Grand Piano', False),
        ('sfz_minimum/Accurate-SalamanderGrandPiano_flat.Recommended.sfz', 'Grand Piano - Lite', False)]),
    ('kw', L + 'upright-kw/x', 'Upright Piano KW', [('UprightPianoKW-20220221.sfz', 'Upright Piano', False)]),
    ('headroom', L + 'headroom-piano/x/BengtNilsson.HeadroomPiano-master', 'Headroom Piano', [
        ('Headroom Piano (NoFX).sfz', 'Yamaha Grand Piano', False),
        ('Intimate Piano.sfz', 'Yamaha Grand Piano - Soft', False)]),
    ('fb', L + 'old-piano-fb/x/PianoFB SFZ+FLAC-20200401', 'Old Piano FB', [('PianoFB 20200401.sfz', 'Honky-tonk Piano', False)]),
  ]),
  ('StageRig Electric Pianos', [
    ('jrhodes', L + 'jrhodes3d/x/jlearman.jRhodes3d-master', 'jRhodes3d', [
        ('jRhodes3d-st.sfz', 'Rhodes Electric Piano', False),
        ('jRhodes3d-sv.sfz', 'Rhodes Electric Piano - Vibrato', False)]),
    ('sullivan', L + 'greg-sullivan-epianos/x/GregSullivan.E-Pianos-master', 'Greg Sullivan E-Pianos', [
        ('Wurlitzer EP200/Wurlitzer EP200.sfz', 'Wurlitzer Electric Piano', False),
        ('CP80/CP80.sfz', 'CP-80 Electric Grand Piano', False),
        ('Pianet T/Pianet T.sfz', 'Pianet Electric Piano', False)]),
    ('fm', L + 'fm-piano1/x/FM-Piano1 SFZ+FLAC-20190916', 'FM Piano 1', [('FM-Piano1 20190916.sfz', 'FM Electric Piano', False)]),
  ]),
  ('StageRig Band', [
    ('bbb', L + 'black-and-blue-basses/x', 'Black And Blue Basses', [('Programs/04-babyblue_warm.sfz', 'Electric Bass', False)]),
    ('meat', L + 'meatbass/x/Meatbass', 'Meatbass', [
        ('Programs/04_pizz.sfz', 'Upright Bass', False),
        ('Programs/02_arco_3vel.sfz', 'Upright Bass - Arco', False)]),
    ('bgg', L + 'black-and-green-guitars/x', 'Black And Green Guitars', [('Programs/04-green_twang.sfz', 'Electric Guitar', False)]),
    ('sax', L + 'weresax/x/Weresax', 'Weresax', [('Programs/Sax1.sfz', 'Alto Sax', False)]),
    ('mtgsax', L + 'mtg-solo-sax/x/MTG Solo Saxophones', 'MTG Solo Saxophones', [
        ('MTG Soprano Sax.sfz', 'Soprano Sax', False),
        ('MTG Tenor Sax.sfz', 'Tenor Sax', False)]),
    ('bear', L + 'bear-sax/x', 'Bear Sax', [('Programs/2-solo-poly.sfz', 'Baritone Sax', False)]),
    ('shiny', L + 'shinyguitar/x/Shinyguitar', 'Shinyguitar', [('Programs/stagerig.sfz', 'Jazz Guitar', False)]),
    ('smolken', L + 'double-bass/x/dsmolken_double_bass', 'Smolken Double Bass', [
        ('d_smolken_rubner_bass_pizz.sfz', 'Jazz Upright Bass', False),
        ('d_smolken_rubner_bass_arco.sfz', 'Upright Bass - Bowed', False)]),
    ('martin', L + 'discord-martin/x/Discord GM/Melodic', 'Discord SFZ GM Bank', [
        ('026-Acoustic Guitar (steel).sfz', 'Acoustic Guitar', False)]),
    ('nylon', L + 'nylon-guitar/x/SpanishClassicalGuitar-SFZ+FLAC-20190618', 'Spanish Classical Guitar', [
        ('SpanishClassicalGuitar-20190618.sfz', 'Nylon Guitar', False)]),
  ]),
  ('StageRig Drums', [
    ('rusty', L + 'big-rusty-drums/x', 'Big Rusty Drums', [('Programs/01-full.sfz', 'Rock Drum Kit', False)]),
    ('muldjord', L + 'muldjord-kit/x/MuldjordKit SFZ+FLAC-20201018', 'MuldjordKit', [('MuldjordKit 20201018.sfz', 'Studio Drum Kit', False, GM_MULDJORD)]),
    ('naked', L + 'naked-drums/x/WilkinsonAudio.NakedDrums-master/Wilkinson Audio/Naked Drums', 'Naked Drums', [
        ('User/Naked Drums GM.sfz', 'Session Drum Kit', False)]),
    ('swirly', L + 'swirly-drums/x', 'Swirly Drums', [('Programs/Full_kit.sfz', 'Brush Drum Kit', False)]),
    ('dm', L + 'drum-machines/x', 'Drum Machines', [('808 Drum Kit.sfz', '808 Drum Kit', False), ('Gritty 808 Drum Kit.sfz', 'Gritty 808 Drum Kit', False)]),
  ]),
  ('StageRig Orchestra', [
    ('vsco', L + 'vsco2-ce/x/VSCO-2-CE-1.1.0', 'VSCO 2 CE', [
        ('ViolinEnsSusVib.sfz', 'Violins', True), ('ViolinEnsPizz.sfz', 'Violins - Pizzicato', True),
        ('ViolaEnsSusVib.sfz', 'Violas', True), ('CelloEnsSusVib.sfz', 'Cellos', True),
        ('CelloEnsPizz.sfz', 'Cellos - Pizzicato', True), ('ContrabassSusVB.sfz', 'Double Bass', True),
        ('Harp.sfz', 'Harp', True), ('TrumpetSusVib.sfz', 'Trumpet', True),
        ('Trumpet - Slurred.sfz', 'Trumpet - Slurred', False), ('FHornSus.sfz', 'French Horn', True),
        ('TromboneSus.sfz', 'Trombone', True), ('TubaSus.sfz', 'Tuba', True), ('FluteSusVib.sfz', 'Flute', True),
        ('OboeSusVib.sfz', 'Oboe', True), ('ClarinetSus.sfz', 'Clarinet', True), ('BassoonSus.sfz', 'Bassoon', True),
        ('Timpani.sfz', 'Timpani', False),
        *[(h + '.sfz', h, False) for h in HITS],
        ('SViolinVib.sfz', 'Solo Violin', 'even'), ('PiccoloSus.sfz', 'Piccolo', 'even'),
        ('TrumpetStac.sfz', 'Trumpet - Short', 'even short'), ('FHornStac.sfz', 'French Horn - Short', 'even short'),
        ('TromboneStac.sfz', 'Trombone - Short', 'even short'), ('TubaStac.sfz', 'Tuba - Short', 'even short'),
        ('ViolinEnsSpic.sfz', 'Violins - Short', 'even short'), ('ViolaEnsSpic.sfz', 'Violas - Short', 'even short'),
        ('CelloEnsSpic.sfz', 'Cellos - Short', 'even short'), ('ContrabassSpic.sfz', 'Double Bass - Short', 'even short'),
        ('ViolinEnsTrem.sfz', 'Violins - Tremolo', 'even'), ('ViolaEnsTrem.sfz', 'Violas - Tremolo', 'even'),
        ('CelloEnsTrem.sfz', 'Cellos - Tremolo', 'even'),
        ('TrumpetHarmonMuteSus.sfz', 'Trumpet - Harmon Mute', 'even'), ('TrumpetStraightMuteSus.sfz', 'Trumpet - Straight Mute', 'even')]),
    ('bigcat', L + 'bigcat-cello/x', 'Karoryfer x bigcat cello', [
        ('Programs/01- Bowed (velocity layer).sfz', 'Solo Cello', False),
        ('Programs/03- Plucked.sfz', 'Solo Cello - Pizzicato', False)]),
    ('scc', L + 'scc-expressive-strings/x/SCC-Expressive-Strings-1.0', 'SCC Expressive Strings', [
        ('SCC Expressive Strings-Key Switch-CC11.sfz', 'Expressive Strings', False),
        ('SCC Expressive Strings-Key Switch-CC1.sfz', 'Expressive Strings (Mod Wheel)', False)]),
    ('choir', L + 'epic-choir/x', 'epic-choir', [
        ('Choir Aahs.sfz', 'Mixed Choir - Aah', False), ('Choir Oohs.sfz', 'Mixed Choir - Ooh', False), ('Choir Ohs.sfz', 'Mixed Choir - Oh', False)]),
  ]),
  ('StageRig Organs and Mallets', [
    ('vcsl', VCSL, 'VCSL', [
        ('Aerophones/Edge-blown Aerophones/Pipe Organ - Loud.sfz', 'Pipe Organ', True),
        ('Aerophones/Edge-blown Aerophones/Renaissance Organ - Full.sfz', 'Renaissance Organ', True),
        ('Chordophones/Zithers/Harpsichord, Flemish - Full.sfz', 'Harpsichord', True),
        ('Idiophones/Struck Idiophones/Vibraphone - Soft Mallets.sfz', 'Vibraphone', True),
        ('Idiophones/Struck Idiophones/Marimba.sfz', 'Marimba', True),
        ('Idiophones/Struck Idiophones/Xylophone - Medium Mallets.sfz', 'Xylophone', True),
        ('Idiophones/Struck Idiophones/Glockenspiel.sfz', 'Glockenspiel', True),
        ('Idiophones/Struck Idiophones/Tubular Bells 1.sfz', 'Tubular Bells', True),
        ('Aerophones/Free Aerophones/Harmonica-Hohner-Special20-F - Normal.sfz', 'Harmonica', True),
        ('Aerophones/Free Aerophones/Harmonica-Hohner-Special20-C - Normal.sfz', 'Harmonica - In C', 'even')]),
    ('steeldrum', L + 'steeldrum/x/jlearman.SteelDrum-main', 'jSteelDrum', [('jSteelDrum.sfz', 'Steel Pan', False)]),
    ('accordion', L + 'button-accordion/x/Button Accordion HN SFZ+FLAC-20240329', 'Button Accordion HN', [
        ('PRESET Button Accordion HN tuned.sfz', 'Accordion', False)]),
  ]),
  ('StageRig World and Percussion', [
    ('vcsl', VCSL, 'VCSL', [
        ('StageRig Percussion Kit.sfz', 'Percussion Kit', False),
        ('Membranophones/Struck Membranophones/Conga.sfz', 'Congas', False),
        ('Membranophones/Struck Membranophones/Bongos.sfz', 'Bongos', False),
        ('Idiophones/Struck Idiophones/Cajon.sfz', 'Cajon', False),
        ('Membranophones/Struck Membranophones/Darbuka.sfz', 'Darbuka', False),
        ('Membranophones/Struck Membranophones/Frame Drum.sfz', 'Frame Drum', False),
        ('Idiophones/Struck Idiophones/Slit Drum.sfz', 'Slit Drum', False),
        ('Idiophones/Struck Idiophones/Gong 1.sfz', 'Gong', False),
        ('Idiophones/Struck Idiophones/Mark Trees.sfz', 'Wind Chimes', False),
        ('Idiophones/Plucked Idiophones/Kalimba, Kenya.sfz', 'Kalimba', True),
        ('Idiophones/Plucked Idiophones/Mbira dzaVadzimu Nyamaropa, Zimbabwe, Low B.sfz', 'Mbira', True),
        ('Idiophones/Struck Idiophones/Balafon - Traditional Mallet.sfz', 'Balafon', True),
        ('Idiophones/Struck Idiophones/Hand Bells, Nepalese.sfz', 'Hand Bells', True),
        ('Idiophones/Friction Idiophones/Wine Glasses - Slow.sfz', 'Glass Harp', True),
        ('Chordophones/Composite Chordophones/Folk Harp.sfz', 'Folk Harp', True),
        ('Chordophones/Composite Chordophones/Strumstick.sfz', 'Strumstick', True),
        ('Chordophones/Zithers/Dan Tranh - Normal.sfz', 'Dan Tranh', True),
        ('Chordophones/Zithers/Psaltery, Bowed and Plucked - Pluck.sfz', 'Psaltery', True),
        ('Aerophones/Edge-blown Aerophones/Baroque Alto Recorder - SusVib.sfz', 'Recorder', True),
        ('Aerophones/Edge-blown Aerophones/Ocarina, Typical - SusVib.sfz', 'Ocarina', True),
        ('Aerophones/Lip Aerophones/Didgeridoo.sfz', 'Didgeridoo', True)]),
    ('ukulele', L + 'ukulele/x/Ukulele SFZ+FLAC-20260811', 'Ukulele', [('Ukulele 20260811.sfz', 'Ukulele', False)]),
    ('ganjo', L + 'ganjo/x/ganjo-main', 'ganjo', [('ganjo.sfz', 'Banjo', False)]),
    ('bagpipe', L + 'bagpipe/x/Bagpipe SFZ+FLAC-20260806', 'Bagpipe', [('Bagpipe 20260806.sfz', 'Bagpipe', False)]),
  ]),
  # Made by tools/sound-effects (fetch.py, then make.py) into libraries/sound-effects/x
  ('StageRig Sound Effects', [
    ('sfx', L + 'sound-effects/x', 'Sound Effects', [
        (k + '.sfz', 'Sound Effects - ' + k, False) for k in
        ('Stage and Show', 'Crowds', 'Weather and Ambience', 'Animals and Outdoors', 'Vehicles', 'Everyday', 'Footsteps and Games',
         'Comedy and Cartoon', 'Jingles', 'Announcer', 'Impacts and Whooshes', 'Explosions and Battle', 'Horror', 'Sci-Fi and Arcade')]),
  ]),
]
