#!/usr/bin/env python3
"""Writes "StageRig Demo.stagerig.json": the setup a new StageRig opens after
it downloads the free packs, so the first keyboard plugged in plays at once.

    make-demo.py        writes build/plugins/StageRig Plugins/Demo/StageRig Demo.stagerig.json
                        and its folder, StageRig Demo.stagerig.charts/

The demo teaches by playing. Its sounds are the packs' own ready sounds (each
.stagerig-sound's "program" is one sound of a setup), grouped in banks, plus
two sounds made here. Eight songs, each showing one thing StageRig does and
saying so in its stage notes ("Try: ..."):

  Sunday Morning    parts change the sound: verse piano, chorus piano and strings
  Build It Up       one sound, four layers, each part turns some on or off
  Eighties Ballad   the DX7: its electric piano, its strings layered on the chorus
  Friday Funk       a sound per part, four in one song
  Gospel Sunday     a split: bass in the left hand, piano or organ in the right
  Night Drive       synths from Surge XT and the DX7
  Late Show         a song with a key: the chart and the scale follow it
  Groove Machine    a backing track (drums, bass, strings from a MIDI file),
                    a count-in, an intro that goes round until Next part

Every song has a chord chart (ChordPro, chords only: original progressions,
no words), in the charts folder beside the setup, where StageRig keeps a
setup's charts and backing tracks. The backing track is written here as a
MIDI file, played on StageRig's General MIDI player. Only what the six sound
packs and the plugins pack hold. StageRig looks every plugin and instrument
up again when it opens a setup, so the paths of this building computer do not
matter.
"""
import copy, json, os, shutil, struct, sys

TOP = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BUILD = os.path.join(TOP, 'build')
PLUGINS = os.path.join(BUILD, 'plugins', 'StageRig Plugins')
OUT = os.path.join(PLUGINS, 'Demo', 'StageRig Demo.stagerig.json')
CHARTS = OUT[:-len('.json')] + '.charts'
HOME = os.path.expanduser('~')

# (bank, ready sounds in it): the packs' best of each kind, so browsing the
# demo's sounds is a tour of what the free packs can do.
BANKS = [
    ('Pianos', ['StageRig Piano', 'Concert Grand', 'Yamaha Grand', 'Soft Grand', 'Bright Grand', 'Upright Piano', 'Honky-tonk Piano',
                'Piano and Strings', 'Piano with Bass Split']),
    ('Electric Pianos', ['Stage Rhodes', 'Rhodes with Vibrato', 'Wurlitzer', 'DX7 Electric Piano',
                         'CP-80 Electric Grand', 'Rhodes with Bass Split', 'Clavinet']),
    ('Organs', ['Hammond B3', 'Church Organ', 'DX7 Organ']),
    ('Strings & Pads', ['String Section', 'OB-X Strings', 'String Machine', 'DX7 Strings', 'Synth Strings', 'OB-X Pad', 'Warm Pad', 'Choir Aahs']),
    ('Brass & Winds', ['Brass Section', 'OB-X Brass', 'Synth Brass', 'Tenor Sax', 'Alto Sax', 'Flute', 'Harmonica']),
    ('Mallets & Bells', ['Vibraphone', 'DX7 Bells', 'Marimba', 'Steel Pan', 'Harp']),
    ('Synths', ['Classic Synth Lead', 'OB-X Lead', 'DX7 Synth Lead', 'Synth Bass', 'DX7 Bass', 'Acid Bass', 'Synth Choir']),
    ('Band', ['Electric Bass', 'Jazz Upright Bass', 'Jazz Guitar', 'Acoustic Guitar', 'Nylon Guitar', 'Session Drums', 'Brush Drums']),
]

# Sounds made here from other ready sounds' instruments: (name, bank, layers, effects from)
# A layer: (ready sound, its slot, low key, high key, gain change)
MADE = [
    # Build It Up: its parts turn these layers on and off
    ('Build It Up', 'Songs', [('StageRig Piano', 0, 0, 127, 0.0), ('Synth Bass', 0, 0, 47, -2.0),
                              ('Warm Pad', 0, 0, 127, -6.0), ('Choir Aahs', 0, 48, 127, -6.0)], 'StageRig Piano'),
    # Sunday Morning's chorus: the same piano as its verses, with Piano and Strings' violins and cellos under it
    ('StageRig Piano and Strings', 'Songs', [('StageRig Piano', 0, 0, 127, 0.0), ('Piano and Strings', 1, 55, 127, 0.0),
                                             ('Piano and Strings', 2, 0, 66, 0.0)], 'StageRig Piano'),
    # Eighties Ballad: the DX7 piano with the DX7 strings under it, the strings off in the verses
    ('DX7 Piano and Strings', 'Songs', [('DX7 Electric Piano', 0, 0, 127, 0.0), ('DX7 Strings', 0, 0, 127, -8.0)],
     'DX7 Electric Piano'),
]
BUILD_IT_UP = {'piano': 0, 'bass': 1, 'pad': 2, 'choir': 3}

C, Db, D, Eb, E, F, Gb, G, Ab, A, Bb, B = range(12)
MAJOR, MINOR, DORIAN, MIXOLYDIAN = 0, 1, 3, 4


def ready_sounds():
    found = {}
    for root, _, files in os.walk(BUILD):
        if not root.endswith('/Sounds') or '/old/' in root + '/':
            continue
        for f in files:
            if f.endswith('.stagerig-sound'):
                found[f[:-len('.stagerig-sound')]] = os.path.join(root, f)
    return found


def program_of(path, name=None, group=''):
    p = copy.deepcopy(json.load(open(path))['program'])
    if name:
        p['name'] = name
    if group:
        p['group'] = group
    return p


# ---- charts -----------------------------------------------------------------------------

def chart(title, key, bpm, about, sections):
    """A ChordPro chart, chords only. sections: (name, rows); a row is a string of
    bars, each bar one or two chords: "C | G/B | Am | F"."""
    lines = ['{title: %s}' % title, '{subtitle: %s}' % about, '{key: %s}' % key, '{tempo: %d}' % bpm, '']
    for name, rows in sections:
        lines.append('{comment: %s}' % name)
        for row in rows:
            bars = []
            for bar in row.split('|'):
                chords = bar.split()
                beats = 4 // len(chords)
                bars.append(' '.join('[%s]%s' % (c, ' .' * (beats - 1)) for c in chords))
            lines.append('| ' + ' | '.join(bars) + ' |')
        lines.append('')
    return '\n'.join(lines)


# ---- the backing track: a MIDI file ---------------------------------------------------------

PPQ = 480

def _vlq(n):
    out = [n & 0x7F]
    n >>= 7
    while n:
        out.insert(0, (n & 0x7F) | 0x80)
        n >>= 7
    return bytes(out)

def _track(events):
    """events: (tick, bytes); sorted, delta-timed, ended."""
    data, last = b'', 0
    for tick, ev in sorted(events, key=lambda e: (e[0], e[1][0] & 0xF0 != 0x80, e[1])):
        data += _vlq(tick - last) + ev
        last = tick
    data += _vlq(0) + b'\xff\x2f\x00'
    return b'MTrk' + struct.pack('>I', len(data)) + data

def _meta(kind, payload):
    return b'\xff' + bytes([kind]) + _vlq(len(payload)) + payload

def groove_machine_midi(bpm, form):
    """Drums (channel 10), bass (2) and strings (4, in the choruses only) over
    `form`: (part, bars, chords per bar). A plain pocket a keyboard can play over."""
    bar = 4 * PPQ
    tempo = [(0, _meta(0x51, struct.pack('>I', round(60_000_000 / bpm))[1:])),
             (0, _meta(0x58, bytes([4, 2, 24, 8]))), (0, _meta(0x03, b'Groove Machine'))]
    drums = [(0, _meta(0x03, b'Drums'))]
    bass = [(0, _meta(0x03, b'Bass')), (0, bytes([0xC1, 33]))]          # Fingered Bass
    strings = [(0, _meta(0x03, b'Strings')), (0, bytes([0xC3, 48]))]    # String Ensemble 1
    ROOT = {'C': 36, 'D': 38, 'E': 40, 'F': 41, 'G': 43, 'A': 45, 'B': 47}

    def note(lst, ch, tick, key, vel, length):
        lst.append((tick, bytes([0x90 | ch, key, vel])))
        lst.append((tick + length, bytes([0x80 | ch, key, 0])))

    def root_of(chord):
        r = ROOT[chord[0]] + (-1 if chord[1:2] == 'b' else 1 if chord[1:2] == '#' else 0)
        return r

    tick = 0
    for part, bars, chords in form:
        loud = part.startswith('Chorus')
        for b in range(bars):
            t0 = tick + b * bar
            # drums: kick on 1 and the "and" of 3, snare on 2 and 4, eighth hats; a crash into each part
            for e in range(8):
                note(drums, 9, t0 + e * PPQ // 2, 46 if (loud and e % 2 == 1) else 42, 70 if e % 2 else 90, PPQ // 4)
            for k in (0, 5 * PPQ // 2):
                note(drums, 9, t0 + k, 36, 105, PPQ // 4)
            for s in (PPQ, 3 * PPQ):
                note(drums, 9, t0 + s, 38, 100, PPQ // 4)
            if b == 0 and part != 'Intro':
                note(drums, 9, t0, 49, 100, PPQ)
            if b == bars - 1 and part != 'Outro':     # a fill into the next part
                for i, k in enumerate((45, 45, 43, 43)):
                    note(drums, 9, t0 + 3 * PPQ + i * PPQ // 4, k, 90, PPQ // 4)
            # bass: root on 1, an octave on the "and" of 2, the fifth on 3, the root pushing into the next bar
            chord = chords[b % len(chords)]
            r = root_of(chord)
            for k, n, vel in ((0, r, 100), (3 * PPQ // 2, r + 12, 80), (2 * PPQ, r + 7, 90), (7 * PPQ // 2, r, 85)):
                note(bass, 1, t0 + k, n, vel, PPQ // 2 - 20)
            if loud:   # strings: the chord held through the bar
                minor = 'm' in chord[1:3] and 'maj' not in chord
                third = 3 if minor else 4
                for n in (r + 24, r + 24 + third, r + 31):
                    note(strings, 3, t0, n, 62, bar - 10)
        tick += bars * bar
    tracks = [_track(tempo), _track(drums), _track(bass), _track(strings)]
    return b'MThd' + struct.pack('>IHHH', 6, 1, len(tracks), PPQ) + b''.join(tracks)


# ---- the setup --------------------------------------------------------------------------------

def main():
    sounds = ready_sounds()
    programs, index = [], {}
    for bank, names in BANKS:
        for n in names:
            if n not in sounds:
                sys.exit('no ready sound called %r in %s' % (n, BUILD))
            index[n] = len(programs)
            programs.append(program_of(sounds[n], group=bank))

    for name, group, layers_, fx in MADE:
        slots = []
        for ready, slot, lo, hi, gain in layers_:
            s = copy.deepcopy(json.load(open(sounds[ready]))['program']['slots'][slot])
            s['lowKey'], s['highKey'] = lo, hi
            s['gainDb'] = round(s.get('gainDb', 0.0) + gain, 1)
            slots.append(s)
        effects = copy.deepcopy(json.load(open(sounds[fx]))['program']['effects'])
        index[name] = len(programs)
        programs.append({'name': name, 'group': group, 'slots': slots, 'effects': effects, 'mappings': []})

    def go(sound):
        return [{'kind': 'program', 'input': 0, 'program': index[sound]}]

    def layers(sound, names, *on):
        """A part playing `sound` with the named layers on and the rest off, its effects on."""
        p = index[sound]
        acts = go(sound)
        for name, slot in names.items():
            acts.append({'kind': 'instrument', 'input': 0, 'program': p, 'slot': slot, 'on': name in on, 'gainDb': 0.0})
        acts.append({'kind': 'effect', 'input': 0, 'program': p, 'chain': -1, 'effect': 0, 'on': True})
        return acts

    charts = {}

    def song(name, bpm, key, notes, parts, chart_text, **extra):
        """parts: (name, seconds, actions[, vamp]); the song starts on its first part's sound."""
        first = next(a['program'] for a in parts[0][2] if a['kind'] == 'program')
        file = name + '.cho'
        charts[file] = chart_text
        s = {'name': name, 'programs': [first], 'tempoBpm': bpm, 'notes': notes,
             'charts': [{'file': file, 'title': 'Chords'}],
             'markers': [dict({'name': p[0], 'seconds': float(p[1]), 'actions': p[2]}, **({'vamp': True} if len(p) > 3 and p[3] else {}))
                         for p in parts]}
        if key is not None:
            s['key'], s['keyMode'] = key
        s.update(extra)
        return s

    # Groove Machine's form: (part, bars, chords per bar); 100 bpm, so a bar is 2.4 s
    GROOVE_BPM = 100
    GROOVE = [('Intro', 4, ['Dm7', 'G7']), ('Verse', 8, ['Dm7', 'G7']), ('Chorus', 8, ['Bbmaj7', 'C', 'Dm7', 'Dm7']),
              ('Solo', 8, ['Dm7', 'G7']), ('Chorus 2', 8, ['Bbmaj7', 'C', 'Dm7', 'Dm7']), ('Outro', 4, ['Dm7', 'G7'])]
    GROOVE_SOUND = {'Intro': 'Stage Rhodes', 'Verse': 'Stage Rhodes', 'Chorus': 'Synth Brass',
                    'Solo': 'Classic Synth Lead', 'Chorus 2': 'Synth Brass', 'Outro': 'Stage Rhodes'}
    groove_parts, at = [], 0
    for part, bars, _ in GROOVE:
        groove_parts.append((part, round(at * 4 * 60 / GROOVE_BPM, 3), go(GROOVE_SOUND[part]), part == 'Intro'))
        at += bars

    songs = [
        song('Sunday Morning', 72, (C, MAJOR),
             'Parts change the sound. The grand alone for the verses; the strings come in under it for the chorus. '
             'Try: Next part (or the numbered buttons under the songs) to move from verse to chorus while you hold a chord: '
             'nothing is cut off.',
             [('Intro', 0, go('StageRig Piano')), ('Verse', 16, go('StageRig Piano')),
              ('Chorus', 48, go('StageRig Piano and Strings')), ('Verse 2', 80, go('StageRig Piano')),
              ('Last Chorus', 112, go('StageRig Piano and Strings')), ('Ending', 144, go('StageRig Piano'))],
             chart('Sunday Morning', 'C', 72, 'A slow ballad: piano, then piano and strings', [
                 ('Intro', ['C | G/B | Am | F']),
                 ('Verse', ['C | G/B | Am | Em', 'F | C/E | Dm7 | G']),
                 ('Chorus', ['F | G | Em | Am', 'F | G | C | C']),
                 ('Ending', ['F | G | C | C'])])),
        song('Build It Up', 96, (G, MAJOR),
             'One sound, four layers: piano, bass under the left hand, a pad, a choir above middle C. '
             'Each part turns layers on or off, so the song grows without changing sound. '
             'Try: watch the INSTRUMENTS list light up and go dark as you step through the parts.',
             [('Intro', 0, layers('Build It Up', BUILD_IT_UP, 'piano')),
              ('Verse', 20, layers('Build It Up', BUILD_IT_UP, 'piano', 'bass')),
              ('Chorus', 60, layers('Build It Up', BUILD_IT_UP, 'piano', 'bass', 'pad', 'choir')),
              ('Bridge', 100, layers('Build It Up', BUILD_IT_UP, 'pad', 'choir')),
              ('Last Chorus', 130, layers('Build It Up', BUILD_IT_UP, 'piano', 'bass', 'pad', 'choir')),
              ('Ending', 170, layers('Build It Up', BUILD_IT_UP, 'piano'))],
             chart('Build It Up', 'G', 96, 'Piano; + bass; + pad and choir; pad and choir; all; piano', [
                 ('Intro', ['G | D/F# | Em | C']),
                 ('Verse', ['G | D/F# | Em | C', 'G | D/F# | C | D']),
                 ('Chorus', ['C | D | Em | G/B', 'C | D | G | G']),
                 ('Bridge', ['Am | Em | C | D']),
                 ('Ending', ['C | D | G | G'])])),
        song('Eighties Ballad', 76, (D, MAJOR),
             "The Yamaha DX7's own electric piano, on Dexed. The chorus brings the DX7's strings in under it: "
             'the same sound, a layer turned on. Try: Dexed\'s Presets... on its instrument for the DX7\'s other 1,120 voices.',
             [('Intro', 0, layers('DX7 Piano and Strings', {'ep': 0, 'strings': 1}, 'ep')),
              ('Verse', 16, layers('DX7 Piano and Strings', {'ep': 0, 'strings': 1}, 'ep')),
              ('Chorus', 48, layers('DX7 Piano and Strings', {'ep': 0, 'strings': 1}, 'ep', 'strings')),
              ('Verse 2', 80, layers('DX7 Piano and Strings', {'ep': 0, 'strings': 1}, 'ep')),
              ('Last Chorus', 112, layers('DX7 Piano and Strings', {'ep': 0, 'strings': 1}, 'ep', 'strings'))],
             chart('Eighties Ballad', 'D', 76, 'DX7 electric piano; its strings join on the chorus', [
                 ('Intro', ['Dmaj7 | Gmaj7 | Dmaj7 | Gmaj7']),
                 ('Verse', ['D | A/C# | Bm7 | Gmaj7', 'Em7 | A | D | A']),
                 ('Chorus', ['G | A | F#m7 | Bm7', 'Em7 | A | D | D'])])),
        song('Friday Funk', 104, (E, DORIAN),
             'A sound per part: clavinet riff, Wurlitzer for the verses, synth brass stabs on the chorus, a lead for the solo. '
             'Try: a footswitch for Next part (Controls > Pedals...), so your hands stay on the keys.',
             [('Riff', 0, go('Clavinet')), ('Verse', 16, go('Wurlitzer')), ('Chorus', 48, go('Synth Brass')),
              ('Solo', 80, go('Classic Synth Lead')), ('Out', 112, go('Clavinet'))],
             chart('Friday Funk', 'Em', 104, 'Clavinet; Wurlitzer; synth brass; lead', [
                 ('Riff', ['Em7 | Em7 | A7 | A7']),
                 ('Verse', ['Em7 | A7 | Em7 | A7', 'Em7 | A7 | Bm7 | Bm7']),
                 ('Chorus', ['Cmaj7 | Bm7 | Am7 | D7', 'Cmaj7 | Bm7 | Am7 | B7']),
                 ('Solo', ['Em7 | A7 | Em7 | A7'])])),
        song('Gospel Sunday', 84, (F, MAJOR),
             'Splits: the left hand plays bass, the right hand the piano, on one keyboard. Hammond for the call, '
             'the church organ to end. Try: select the bass in INSTRUMENTS and move its KEY RANGE to change where the split is.',
             [('Intro', 0, go('Hammond B3')), ('Verse', 16, go('Piano with Bass Split')),
              ('Chorus', 48, go('Hammond B3')), ('Ending', 96, go('Church Organ'))],
             chart('Gospel Sunday', 'F', 84, 'Hammond; piano with bass; Hammond; church organ', [
                 ('Intro', ['F | Bb/F | F | C7']),
                 ('Verse', ['F | F7/A | Bb | Bdim7', 'F/C | D7 | Gm7 C7 | F']),
                 ('Chorus', ['Bb | F/A | Gm7 | F', 'Bb | F/A | Gm7 C7 | F']),
                 ('Ending', ['Bb | Bbm | F | F'])])),
        song('Night Drive', 118, (A, MINOR),
             'Synths: a Surge XT pad to open, the DX7 bass for the groove, a string machine on the chorus, a lead on top. '
             'Try: MIDI mappings (bottom right), Learn MIDI, and turn a knob on your keyboard to make it the filter.',
             [('Intro', 0, go('Warm Pad')), ('Groove', 16, go('DX7 Bass')), ('Chorus', 48, go('String Machine')),
              ('Lead', 80, go('Classic Synth Lead')), ('Fade', 112, go('Warm Pad'))],
             chart('Night Drive', 'Am', 118, 'Pad; DX7 bass; string machine; lead; pad', [
                 ('Intro', ['Am | F | C | G']),
                 ('Groove', ['Am | Am | F | G', 'Am | Am | F | E']),
                 ('Chorus', ['F | G | Am | Am', 'F | G | E | E']),
                 ('Lead', ['Am | F | C | G'])])),
        song('Late Show', 132, (Bb, MAJOR),
             'A song with a key (B flat). Rhodes with the bass in the left hand, tenor sax for the head and the solo. '
             'Try: Edit... on the song and set Transpose to -2, for a singer who wants it lower: '
             'you still play the chart as written, in B flat, and the band hears A flat.',
             [('Head', 0, go('Tenor Sax')), ('Comping', 32, go('Rhodes with Bass Split')),
              ('Sax Solo', 64, go('Tenor Sax')), ('Out Head', 96, go('Rhodes with Bass Split'))],
             chart('Late Show', 'Bb', 132, 'Tenor sax; Rhodes with bass; sax; Rhodes', [
                 ('Head', ['Bbmaj7 | G7 | Cm7 | F7', 'Dm7 G7 | Cm7 F7 | Bbmaj7 | Cm7 F7']),
                 ('Bridge', ['D7 | D7 | G7 | G7', 'C7 | C7 | F7 | F7']),
                 ('Solo', ['Bbmaj7 G7 | Cm7 F7 | Dm7 G7 | Cm7 F7'])])),
        song('Groove Machine', GROOVE_BPM, (D, DORIAN),
             'A backing track: drums, bass and (in the choruses) strings from a MIDI file, on the General MIDI player. '
             'Press Play: a bar of count-in, then the intro goes round until you press Next part. '
             'The keyboard changes sound with each part: Rhodes, synth brass on the chorus, a lead for the solo. '
             'Try: Parts and backing track... to see the parts on the timeline, mute the bass, or open its notes.',
             groove_parts,
             chart('Groove Machine', 'Dm', GROOVE_BPM, 'With a backing track; the intro repeats until Next part',
                   [(part, [' | '.join((chords * 4)[:4])] * (bars // 4)) for part, bars, chords in GROOVE]),
             stems=[{'file': 'Groove Machine.mid', 'name': 'Drums, bass and strings'}],
             countInBeats=4, countInOutput=0, jumpAt='bar'),
    ]

    keys = {'name': 'Keys', 'midiDeviceIdentifier': '', 'midiDeviceName': '', 'channel': 0,
            'respondToProgramChange': True, 'programChangeChannel': -1, 'currentProgram': 0,
            'programs': [dict(p, index=i) for i, p in enumerate(programs)]}
    setup = {'format': 'stagerig-setup', 'version': 2, 'unloadAfterChange': True, 'preloadAllPrograms': False,
             'releaseTailSeconds': 4.0, 'holdAcrossChange': True, 'programChangesPickScenes': False,
             'tempoBpm': 120.0, 'tapTempoCC': 0, 'inputs': [keys], 'songs': songs,
             'sets': [{'name': 'Demo set', 'songs': list(range(len(songs)))}],
             'currentSet': 0, 'currentSongInSet': 0}
    text = json.dumps(setup, indent=1, ensure_ascii=False)
    if HOME in text:
        sys.exit('the demo names a folder of this computer: ' + HOME)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, 'w') as f:
        f.write(text + '\n')
    shutil.rmtree(CHARTS, ignore_errors=True)
    os.makedirs(CHARTS)
    for name, body in charts.items():
        with open(os.path.join(CHARTS, name), 'w') as f:
            f.write(body + '\n')
    with open(os.path.join(CHARTS, 'Groove Machine.mid'), 'wb') as f:
        f.write(groove_machine_midi(GROOVE_BPM, GROOVE))
    print('%s: %d sounds, %d songs, %d files beside it' % (OUT, len(programs), len(songs), len(charts) + 1))


if __name__ == '__main__':
    main()
