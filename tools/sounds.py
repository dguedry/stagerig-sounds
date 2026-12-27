"""The ready sounds: whole programs, built from the packs' instruments and a
reverb, that StageRig lists under Add instrument > Ready sound.

A sound is (pack, name, kind, about, layers, reverb). A layer is
(instrument, lowKey, highKey, gainDb): the instrument as "Pack/path/in/it.sfz"
under the build folder. A sound may use another pack's instrument; StageRig
then says it needs that pack until it is installed. reverb is 'hall', 'room',
'plate' or None. The levels in levels.json are added to each sound so they
all play at one loudness.
"""

P, EP, BAND, DR, ORCH, OM, WP, FX = ('StageRig Pianos', 'StageRig Electric Pianos', 'StageRig Band', 'StageRig Drums', 'StageRig Orchestra',
                                     'StageRig Organs and Mallets', 'StageRig World and Percussion', 'StageRig Sound Effects')

GRAND = P + '/Accurate-Salamander Grand Piano/sfz_live/Grand Piano.sfz'
BRIGHT = P + '/Accurate-Salamander Grand Piano/sfz_live/Bright Grand Piano.sfz'
LITE = P + '/Accurate-Salamander Grand Piano/sfz_minimum/Grand Piano - Lite.sfz'
UPRIGHT = P + '/Upright Piano KW/Upright Piano.sfz'
YAMAHA = P + '/Headroom Piano/Yamaha Grand Piano.sfz'
YAMAHA_SOFT = P + '/Headroom Piano/Yamaha Grand Piano - Soft.sfz'
HONKY = P + '/Old Piano FB/Honky-tonk Piano.sfz'
RHODES = EP + '/jRhodes3d/Rhodes Electric Piano.sfz'
RHODES_V = EP + '/jRhodes3d/Rhodes Electric Piano - Vibrato.sfz'
WURLI = EP + '/Greg Sullivan E-Pianos/Wurlitzer EP200/Wurlitzer Electric Piano.sfz'
CP80 = EP + '/Greg Sullivan E-Pianos/CP80/CP-80 Electric Grand Piano.sfz'
PIANET = EP + '/Greg Sullivan E-Pianos/Pianet T/Pianet Electric Piano.sfz'
FM = EP + '/FM Piano 1/FM Electric Piano.sfz'
EBASS = BAND + '/Black And Blue Basses/Programs/Electric Bass.sfz'
UBASS = BAND + '/Meatbass/Programs/Upright Bass.sfz'
ARCO = BAND + '/Meatbass/Programs/Upright Bass - Arco.sfz'
JAZZBASS = BAND + '/Smolken Double Bass/Jazz Upright Bass.sfz'
BOWED = BAND + '/Smolken Double Bass/Upright Bass - Bowed.sfz'
JAZZGUITAR = BAND + '/Shinyguitar/Programs/Jazz Guitar.sfz'
STEELDRUM = OM + '/jSteelDrum/Steel Pan.sfz'
GUITAR = BAND + '/Black And Green Guitars/Programs/Electric Guitar.sfz'
SAX = BAND + '/Weresax/Programs/Alto Sax.sfz'
SOPRANO = BAND + '/MTG Solo Saxophones/Soprano Sax.sfz'
TENOR = BAND + '/MTG Solo Saxophones/Tenor Sax.sfz'
BARI = BAND + '/Bear Sax/Programs/Baritone Sax.sfz'
ACOUSTIC = BAND + '/Discord SFZ GM Bank/Acoustic Guitar.sfz'
NYLON = BAND + '/Spanish Classical Guitar/Nylon Guitar.sfz'
CELLO = ORCH + '/Karoryfer x bigcat cello/Programs/Solo Cello.sfz'
CELLO_PIZZ = ORCH + '/Karoryfer x bigcat cello/Programs/Solo Cello - Pizzicato.sfz'
SCC = ORCH + '/SCC Expressive Strings/Expressive Strings.sfz'
SCC_WHEEL = ORCH + '/SCC Expressive Strings/Expressive Strings (Mod Wheel).sfz'
ROCK = DR + '/Big Rusty Drums/Programs/Rock Drum Kit.sfz'
STUDIO = DR + '/MuldjordKit/Studio Drum Kit.sfz'
SESSION = DR + '/Naked Drums/User/Session Drum Kit.sfz'
BRUSHES = DR + '/Swirly Drums/Programs/Brush Drum Kit.sfz'
E808 = DR + '/Drum Machines/808 Drum Kit.sfz'
GRITTY808 = DR + '/Drum Machines/Gritty 808 Drum Kit.sfz'
V = lambda n: ORCH + '/VSCO 2 CE/' + n + '.sfz'
VCSL = OM + '/VCSL/'
ORGAN = VCSL + 'Aerophones/Edge-blown Aerophones/Pipe Organ.sfz'
RENORGAN = VCSL + 'Aerophones/Edge-blown Aerophones/Renaissance Organ.sfz'
HARPSI = VCSL + 'Chordophones/Zithers/Harpsichord.sfz'
M = lambda n: VCSL + 'Idiophones/Struck Idiophones/' + n + '.sfz'
HARMONICA = VCSL + 'Aerophones/Free Aerophones/Harmonica.sfz'
HARMONICA_C = VCSL + 'Aerophones/Free Aerophones/Harmonica - In C.sfz'
ACCORDION = OM + '/Button Accordion HN/Accordion.sfz'

CHOIR = lambda v: ORCH + '/epic-choir/Mixed Choir - ' + v + '.sfz'
W = lambda n: WP + '/VCSL/' + n + '.sfz'
PERC = W('Percussion Kit')
SI, MB, PI = 'Idiophones/Struck Idiophones/', 'Membranophones/Struck Membranophones/', 'Idiophones/Plucked Idiophones/'
UKULELE = WP + '/Ukulele/Ukulele.sfz'
BANJO = WP + '/ganjo/Banjo.sfz'
BAGPIPE = WP + '/Bagpipe/Bagpipe.sfz'

ALL = (0, 127, 0.0)
def one(f, r): return [(f,) + ALL], r

SOUNDS = [
    # Pianos
    (P, 'Concert Grand', 'Pianos & Keys', 'The grand piano in a concert hall', *one(GRAND, 'hall')),
    (P, 'Studio Grand', 'Pianos & Keys', 'The grand piano close up, in a small room', *one(GRAND, 'room')),
    (P, 'Bright Grand', 'Pianos & Keys', 'A brighter grand that cuts through a band', *one(BRIGHT, 'room')),
    (P, 'Grand Piano (light on memory)', 'Pianos & Keys', 'The grand with fewer recordings, for a small computer', *one(LITE, 'room')),
    (P, 'Yamaha Grand', 'Pianos & Keys', 'A Yamaha C3 grand, its close and room microphones together', *one(YAMAHA, 'room')),
    (P, 'Soft Grand', 'Pianos & Keys', 'The Yamaha grand played softly, warm and close, for ballads', *one(YAMAHA_SOFT, 'hall')),
    (P, 'Upright Piano', 'Pianos & Keys', 'A Kawai upright in a living room', *one(UPRIGHT, 'room')),
    (P, 'Honky-tonk Piano', 'Pianos & Keys', 'An old, out-of-tune bar-room piano', *one(HONKY, 'room')),
    (P, 'Piano and Strings', 'Pianos & Keys', 'The grand with a string section under it',
     [(GRAND, 0, 127, 0.0), (V('Violins'), 55, 127, -8.0), (V('Cellos'), 0, 66, -8.0)], 'hall'),
    (P, 'Piano with Bass Split', 'Pianos & Keys', 'Electric bass below middle C, the grand above',
     [(EBASS, 0, 59, 0.0), (GRAND, 60, 127, 0.0)], 'room'),
    # Electric pianos
    (EP, 'Stage Rhodes', 'Pianos & Keys', 'A 1977 Rhodes Mark I', *one(RHODES, 'room')),
    (EP, 'Rhodes with Vibrato', 'Pianos & Keys', 'The Rhodes with its stereo vibrato', *one(RHODES_V, 'room')),
    (EP, 'Wurlitzer', 'Pianos & Keys', 'A Wurlitzer EP200', *one(WURLI, 'room')),
    (EP, 'CP-80 Electric Grand', 'Pianos & Keys', 'The Yamaha CP-80 of 80s ballads', *one(CP80, 'hall')),
    (EP, 'Pianet', 'Pianos & Keys', 'A Hohner Pianet T', *one(PIANET, 'room')),
    (EP, 'FM Electric Piano', 'Pianos & Keys', 'The DX7-style electric piano', *one(FM, 'plate')),
    (EP, 'Rhodes with Bass Split', 'Pianos & Keys', 'Electric bass below middle C, the Rhodes above',
     [(EBASS, 0, 59, 0.0), (RHODES, 60, 127, 0.0)], 'room'),
    # Band
    (BAND, 'Electric Bass', 'Bass', 'A warm electric bass, played with the fingers', *one(EBASS, None)),
    (BAND, 'Upright Bass', 'Bass', 'A plucked double bass, for jazz', *one(UBASS, 'room')),
    (BAND, 'Bowed Upright Bass', 'Bass', 'The double bass played with a bow', *one(ARCO, 'hall')),
    (BAND, 'Jazz Upright Bass', 'Bass', 'A 1958 double bass, plucked, for walking lines', *one(JAZZBASS, 'room')),
    (BAND, 'Bowed Double Bass', 'Bass', 'The 1958 double bass played with a bow, for ballads and film', *one(BOWED, 'hall')),
    (BAND, 'Jazz Guitar', 'Guitars', 'An archtop jazz guitar through its pickup', *one(JAZZGUITAR, 'room')),
    (BAND, 'Electric Guitar', 'Guitars', 'A clean hollowbody electric', *one(GUITAR, 'room')),
    (BAND, 'Alto Sax', 'Woodwinds', 'An alto saxophone', *one(SAX, 'plate')),
    (BAND, 'Tenor Sax', 'Woodwinds', 'A tenor saxophone', *one(TENOR, 'plate')),
    (BAND, 'Soprano Sax', 'Woodwinds', 'A soprano saxophone', *one(SOPRANO, 'plate')),
    (BAND, 'Baritone Sax', 'Woodwinds', 'A 1926 Conn baritone saxophone', *one(BARI, 'room')),
    (BAND, 'Acoustic Guitar', 'Guitars', 'A Martin steel-string acoustic', *one(ACOUSTIC, 'room')),
    (BAND, 'Nylon Guitar', 'Guitars', 'A Spanish classical guitar', *one(NYLON, 'room')),
    # Drums
    (DR, 'Rock Drums', 'Drums & Percussion', 'A big 1980s kit, on the General MIDI drum keys', *one(ROCK, 'room')),
    (DR, 'Studio Drums', 'Drums & Percussion', 'A Tama kit, on the General MIDI drum keys', *one(STUDIO, 'room')),
    (DR, 'Session Drums', 'Drums & Percussion', 'A Yamaha studio kit, recorded close and in the room, on the General MIDI drum keys',
     *one(SESSION, None)),
    (DR, 'Brush Drums', 'Drums & Percussion', 'A jazz kit played with brushes, on the General MIDI drum keys (snare stirs on keys 60 to 64)',
     *one(BRUSHES, 'room')),
    (DR, '808 Drums', 'Drums & Percussion', 'The sixteen voices of a Roland TR-08, the remake of the TR-808 drum machine, on the General MIDI drum keys',
     *one(E808, None)),
    (DR, 'Gritty 808 Drums', 'Drums & Percussion', 'A dirtier set of 808 drum hits, on the General MIDI drum keys', *one(GRITTY808, None)),
    # Orchestra
    (ORCH, 'String Section', 'Strings', 'Violins, violas, cellos and basses across the keyboard',
     [(V('Violins'), 55, 127, 0.0), (V('Violas'), 48, 76, -3.0), (V('Cellos'), 0, 62, 0.0),
      (V('Double Bass'), 0, 47, -3.0)], 'hall'),
    (ORCH, 'Violins', 'Strings', 'A violin section', *one(V('Violins'), 'hall')),
    (ORCH, 'Cellos', 'Strings', 'A cello section', *one(V('Cellos'), 'hall')),
    (ORCH, 'Pizzicato Strings', 'Strings', 'Plucked violins and cellos',
     [(V('Violins - Pizzicato'), 55, 127, 0.0), (V('Cellos - Pizzicato'), 0, 62, 0.0)], 'hall'),
    (ORCH, 'Short Strings', 'Strings', 'The string section in short, bouncing notes, for stabs and rhythms',
     [(V('Violins - Short'), 55, 127, 0.0), (V('Violas - Short'), 48, 76, -1.5), (V('Cellos - Short'), 0, 62, 4.4),
      (V('Double Bass - Short'), 0, 47, 3.6)], 'hall'),
    (ORCH, 'Tremolo Strings', 'Strings', 'Violins, violas and cellos trembling, for tension and big endings',
     [(V('Violins - Tremolo'), 55, 127, 5.7), (V('Violas - Tremolo'), 48, 76, -0.6), (V('Cellos - Tremolo'), 0, 62, 0.0)], 'hall'),
    (ORCH, 'Solo Violin', 'Strings', 'One violin, with vibrato', *one(V('Solo Violin'), 'hall')),
    (ORCH, 'Expressive Strings', 'Strings', 'A string ensemble shaped by an expression pedal (CC 11): it swells and brightens as you push. '
     'The lowest and highest keys switch how it plays: A0 bowed, A#0 bowed by velocity, B0 staccato, A7 tremolo, A#7 tremolo by velocity, '
     'B7 bowed fading to tremolo with the soft pedal, C8 pizzicato', *one(SCC, 'hall')),
    (ORCH, 'Expressive Strings (Mod Wheel)', 'Strings', 'The expressive string ensemble, swelling with the mod wheel instead of a pedal; '
     'the same keys at both ends switch how it plays', *one(SCC_WHEEL, 'hall')),
    (ORCH, 'Harp', 'Strings', 'A concert harp', *one(V('Harp'), 'hall')),
    (ORCH, 'Solo Cello', 'Strings', 'One cello, close and expressive', *one(CELLO, 'hall')),
    (ORCH, 'Solo Cello Pizzicato', 'Strings', 'One cello, plucked', *one(CELLO_PIZZ, 'room')),
    (ORCH, 'Cello and Piano', 'Pianos & Keys', 'The solo cello below middle C, the grand above',
     [(CELLO, 0, 59, 0.0), (GRAND, 60, 127, 0.0)], 'hall'),
    (ORCH, 'Brass Section', 'Brass', 'Trumpet, horn, trombone and tuba across the keyboard',
     [(V('Trumpet'), 58, 127, 0.0), (V('French Horn'), 46, 79, -2.0), (V('Trombone'), 36, 65, 0.0),
      (V('Tuba'), 0, 47, -2.0)], 'hall'),
    (ORCH, 'Short Brass', 'Brass', 'Trumpet, horn, trombone and tuba in short, punched notes',
     [(V('Trumpet - Short'), 58, 127, 6.6), (V('French Horn - Short'), 46, 79, -2.0), (V('Trombone - Short'), 36, 65, 6.6),
      (V('Tuba - Short'), 0, 47, 5.2)], 'hall'),
    (ORCH, 'Harmon Mute Trumpet', 'Brass', 'A trumpet with the soft, close mute of a jazz ballad', *one(V('Trumpet - Harmon Mute'), 'plate')),
    (ORCH, 'Straight Mute Trumpet', 'Brass', 'A trumpet with the bright, biting mute of a big band', *one(V('Trumpet - Straight Mute'), 'plate')),
    (ORCH, 'French Horn', 'Brass', 'A French horn', *one(V('French Horn'), 'hall')),
    (ORCH, 'Trumpet', 'Brass', 'A trumpet', *one(V('Trumpet'), 'hall')),
    (ORCH, 'Woodwinds', 'Woodwinds', 'Flute, oboe, clarinet and bassoon across the keyboard',
     [(V('Flute'), 67, 127, 0.0), (V('Oboe'), 58, 81, -2.0), (V('Clarinet'), 48, 72, -2.0),
      (V('Bassoon'), 0, 55, 0.0)], 'hall'),
    (ORCH, 'Flute', 'Woodwinds', 'A concert flute', *one(V('Flute'), 'hall')),
    (ORCH, 'Piccolo', 'Woodwinds', 'A piccolo', *one(V('Piccolo'), 'hall')),
    (ORCH, 'Clarinet', 'Woodwinds', 'A clarinet', *one(V('Clarinet'), 'hall')),
    (ORCH, 'Timpani', 'Drums & Percussion', 'Orchestral timpani', *one(V('Timpani'), 'hall')),
    (ORCH, 'Orchestra Hit', 'Strings', 'The whole orchestra in one stab, as on 1980s records: a minor chord with the root in every octave',
     *one(V('Orchestra Hit'), 'hall')),
    (ORCH, 'Orchestra Hit - Major', 'Strings', 'The orchestra stab as a major chord', *one(V('Orchestra Hit - Major'), 'hall')),
    (ORCH, 'Orchestra Hit - Open', 'Strings', 'The orchestra stab with root and fifth only: it fits any key',
     *one(V('Orchestra Hit - Open'), 'hall')),
    (ORCH, 'Orchestra Hit - Petrushka', 'Strings', 'The orchestra stab as two major chords a tritone apart, the clash of Stravinsky\'s Petrushka',
     *one(V('Orchestra Hit - Petrushka'), 'hall')),
    (ORCH, 'Mixed Choir', 'Voices', 'Sopranos, altos, tenors and basses singing "aah" together (hold the mod wheel up for full voice)',
     *one(CHOIR('Aah'), 'hall')),
    (ORCH, 'Mixed Choir Oohs', 'Voices', 'The choir singing "ooh", soft and round', *one(CHOIR('Ooh'), 'hall')),
    (ORCH, 'Mixed Choir Ohs', 'Voices', 'The choir singing "oh"', *one(CHOIR('Oh'), 'hall')),
    (ORCH, 'Choir and Strings', 'Voices', 'The choir over the string section',
     [(CHOIR('Aah'), 0, 127, 0.0), (V('Violins'), 55, 127, -6.0), (V('Cellos'), 0, 62, -6.0)], 'hall'),
    # Organs and mallets
    (OM, 'Church Organ', 'Organs', 'A pipe organ in a big church', *one(ORGAN, 'hall')),
    (OM, 'Renaissance Organ', 'Organs', 'A small chamber pipe organ', *one(RENORGAN, 'hall')),
    (OM, 'Harpsichord', 'Pianos & Keys', 'A Flemish harpsichord', *one(HARPSI, 'room')),
    (OM, 'Vibraphone', 'Mallets & Bells', 'A vibraphone, soft mallets', *one(M('Vibraphone'), 'room')),
    (OM, 'Marimba', 'Mallets & Bells', 'A marimba', *one(M('Marimba'), 'room')),
    (OM, 'Glockenspiel', 'Mallets & Bells', 'A glockenspiel', *one(M('Glockenspiel'), 'hall')),
    (OM, 'Tubular Bells', 'Mallets & Bells', 'Orchestral chimes', *one(M('Tubular Bells'), 'hall')),
    (OM, 'Steel Pan', 'Mallets & Bells', 'A hand-made Trinidad steel drum (it plays from middle C up two octaves)', *one(STEELDRUM, 'room')),
    (OM, 'Accordion', 'Woodwinds', 'A button accordion', *one(ACCORDION, 'room')),
    (OM, 'Harmonica', 'Woodwinds', 'A Hohner harmonica in F', *one(HARMONICA, 'room')),
    (OM, 'Harmonica in C', 'Woodwinds', 'A Hohner harmonica in C', *one(HARMONICA_C, 'room')),
    # World and percussion
    (WP, 'Percussion Kit', 'Drums & Percussion',
     'Tambourine, cowbell, bongos, congas, shakers, claves, triangles and more, on the General MIDI percussion keys, to play beside any drum kit',
     *one(PERC, 'room')),
    (WP, 'Drums and Percussion', 'Drums & Percussion', 'The studio drum kit with the hand percussion on the keys above it',
     [(STUDIO, 0, 127, 0.0), (PERC, 54, 127, -2.0)], 'room'),
    (WP, 'Congas', 'Drums & Percussion', 'Quinto, conga and tumba, open and muted, from middle C up', *one(W(MB + 'Congas'), 'room')),
    (WP, 'Bongos', 'Drums & Percussion', 'High and low bongos, open, muted and rolled, from middle C up', *one(W(MB + 'Bongos'), 'room')),
    (WP, 'Cajon', 'Drums & Percussion', 'A cajon: bass, slap and tip on middle C and the two keys above', *one(W(SI + 'Cajon'), 'room')),
    (WP, 'Darbuka', 'Drums & Percussion', 'A darbuka, five strokes from middle C up', *one(W(MB + 'Darbuka'), 'room')),
    (WP, 'Frame Drum', 'Drums & Percussion', 'Two frame drums, hand and stick, from middle C up', *one(W(MB + 'Frame Drum'), 'room')),
    (WP, 'Slit Drum', 'Drums & Percussion', 'A wooden log drum, high and low, on middle C and the key above', *one(W(SI + 'Slit Drum'), 'room')),
    (WP, 'Gong', 'Mallets & Bells', 'A big gong: struck, softer, and scraped, from middle C up', *one(W(SI + 'Gong'), 'hall')),
    (WP, 'Wind Chimes', 'Mallets & Bells', 'Bar chimes swept up, down and at random, from middle C up', *one(W(SI + 'Wind Chimes'), 'hall')),
    (WP, 'Kalimba', 'Mallets & Bells', 'A Kenyan thumb piano', *one(W(PI + 'Kalimba'), 'room')),
    (WP, 'Mbira', 'Mallets & Bells', 'A Zimbabwean mbira, its buzz and all', *one(W(PI + 'Mbira'), 'room')),
    (WP, 'Balafon', 'Mallets & Bells', 'A West African wooden xylophone', *one(W(SI + 'Balafon'), 'room')),
    (WP, 'Hand Bells', 'Mallets & Bells', 'Nepalese hand bells', *one(W(SI + 'Hand Bells'), 'hall')),
    (WP, 'Glass Harp', 'Mallets & Bells', 'Wine glasses played with a wet finger', *one(W('Idiophones/Friction Idiophones/Glass Harp'), 'hall')),
    (WP, 'Folk Harp', 'Strings', 'A small lever harp', *one(W('Chordophones/Composite Chordophones/Folk Harp'), 'hall')),
    (WP, 'Dan Tranh', 'Strings', 'The Vietnamese zither', *one(W('Chordophones/Zithers/Dan Tranh'), 'room')),
    (WP, 'Psaltery', 'Strings', 'A plucked psaltery', *one(W('Chordophones/Zithers/Psaltery'), 'room')),
    (WP, 'Strumstick', 'Guitars', 'A three-string strumstick, a dulcimer you hold like a guitar',
     *one(W('Chordophones/Composite Chordophones/Strumstick'), 'room')),
    (WP, 'Ukulele', 'Guitars', 'A tenor ukulele', *one(UKULELE, 'room')),
    (WP, 'Banjo', 'Guitars', 'A six-string banjo', *one(BANJO, 'room')),
    (WP, 'Bagpipe', 'Woodwinds', 'A bagpipe in G: its two drones on the lowest two octaves, the chanter from the F above middle C',
     *one(BAGPIPE, 'room')),
    (WP, 'Recorder', 'Woodwinds', 'An alto recorder', *one(W('Aerophones/Edge-blown Aerophones/Recorder'), 'room')),
    (WP, 'Ocarina', 'Woodwinds', 'An ocarina', *one(W('Aerophones/Edge-blown Aerophones/Ocarina'), 'room')),
    (WP, 'Didgeridoo', 'Woodwinds', 'A didgeridoo', *one(W('Aerophones/Lip Aerophones/Didgeridoo'), 'room')),
    # Sound effects: one a key from C2 up, dry (Keys.txt in the pack says what is on each key)
    *[(FX, 'Sound Effects - ' + k, 'Other', about + '. One sound a key from C2 up: it plays while the key is down; Keys.txt in the pack lists them',
       *one(FX + '/Sound Effects/Sound Effects - ' + k + '.sfz', None)) for k, about in (
        ('Stage and Show', 'Applause, fanfares, a drum roll, ba-dum-tss, the sad trombone, buzzers, a record scratch and more for a show'),
        ('Weather and Ambience', 'Thunder, then rain, water, wind, fire, a city, eerie places and more that go round while a key is held'),
        ('Comedy and Cartoon', 'Slide whistles, boings, springs, pops, a tumble down the stairs and more for a laugh'),
        ('Impacts and Whooshes', 'Film drums and slams, booms, braams, explosions, risers, whooshes and magic sparkles'),
        ('Sci-Fi and Arcade', 'Lasers, zaps, power-ups, coins, explosions, engines, computers and an arcade voice'),
        ('Everyday', 'Doorbells, doors, phones, clocks, bells, a cash register, a camera, paper, water, a cat and a dog'),
        ('Crowds', 'A stadium, a roaring crowd, a goal, cheering, an encore, booing, gasps, laughter and a hall before the show, each going round while its key is held'),
        ('Vehicles', 'Engines idling, starting and revving, horns, skids, crashes, helicopters and trains'),
        ('Animals and Outdoors', 'Birds, frogs, cats, dogs, roars, waves, rain, wind, thunder, an axe, a falling tree and a fishing line'),
        ('Explosions and Battle', 'Explosions near and far, bombs, gunshots, a machine gun, ricochets, rockets, blades and shouted orders'),
        ('Announcer', 'A game announcer: three, two, one, fight, the rounds, you win, you lose, game over, and a woman with ready, set, go and more'),
        ('Horror', 'Dread, stings, jump scares, a music box, whispers, chains, ghosts, zombies, monsters, screams and a heavy door'),
        ('Jingles', 'Short tunes for a win, a loss, a level or a high score: game jingles, and sax, pizzicato, steel drum, 8-bit and hit ones'),
        ('Footsteps and Games', 'Footsteps on ten grounds, cards, chips and dice, doors, levers and locks, and things breaking'))],
]

# The reverbs, as StageRig describes them: Dragonfly's, or Calf's where a Linux
# has no Dragonfly (Fedora). Their own default settings, for now.
def _plugin(name, maker, uri, uid):
    return ('<?xml version="1.0" encoding="UTF-8"?> <PLUGIN name="%s" format="LV2" category="Reverb Plugin" manufacturer="%s" '
            'version="" file="%s" uniqueId="%s" isInstrument="0" fileTime="0" infoUpdateTime="0" numInputs="2" numOutputs="2" '
            'isShell="0" hasARAExtension="0" uid="%s"/>' % (name, maker, uri, uid, uid))

CALF = _plugin('Calf Reverb', 'Calf Studio Gear', 'http://calf.sourceforge.net/plugins/Reverb', '739c65f9')
REVERBS = {
    'hall':  _plugin('Dragonfly Hall Reverb', 'Michael Willis and Rob vd Berg', 'https://github.com/michaelwillis/dragonfly-reverb', '64ee1835'),
    'room':  _plugin('Dragonfly Room Reverb', 'Michael Willis', 'urn:dragonfly:room', '75fdafbe'),
    'plate': _plugin('Dragonfly Plate Reverb', 'Michael Willis', 'urn:dragonfly:plate', '499a8893'),
}
