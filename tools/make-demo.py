#!/usr/bin/env python3
"""Writes "StageRig Demo.stagerig.json": the setup a new StageRig opens after
it downloads the free packs, so the first keyboard plugged in plays at once.

    make-demo.py        writes build/plugins/StageRig Plugins/Demo/StageRig Demo.stagerig.json

Its sounds are the packs' own ready sounds (each .stagerig-sound's "program"
is one sound of a setup), grouped in banks, plus one sound made here whose
layers the song "Build It Up" turns on and off part by part. Six songs, each
with a tempo, a stage note and parts, played by hand (no recordings, no click),
and a set list with them in order. Only what the six sound packs and the
plugins pack hold. StageRig looks every plugin and instrument up again when it
opens a setup, so the paths of this building computer do not matter.
"""
import copy, json, os, sys

TOP = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BUILD = os.path.join(TOP, 'build')
PLUGINS = os.path.join(BUILD, 'plugins', 'StageRig Plugins')
OUT = os.path.join(PLUGINS, 'Demo', 'StageRig Demo.stagerig.json')
HOME = os.path.expanduser('~')

# (bank, ready sounds in it)
BANKS = [
    ('Pianos', ['Concert Grand', 'Bright Grand', 'Upright Piano', 'Piano and Strings', 'Piano with Bass Split']),
    ('Electric Pianos', ['Stage Rhodes', 'Wurlitzer', 'Rhodes with Bass Split', 'DX7 Electric Piano',
                         'Suitcase Electric Piano', 'Clavinet']),
    ('Organs', ['Hammond B3', 'Church Organ']),
    ('Strings & Pads', ['String Section', 'Warm Pad', 'Synth Strings', 'Choir Aahs']),
    ('Brass & Winds', ['Brass Section', 'Synth Brass', 'Tenor Sax', 'Woodwinds']),
    ('Synths', ['Classic Synth Lead', 'Synth Bass', 'Acid Bass', 'Synth Choir']),
    ('Band', ['Electric Bass', 'Acoustic Guitar', 'Nylon Guitar', 'Studio Drums']),
]

# The sound whose layers the parts of "Build It Up" turn on and off: (ready sound, its slot, low key, high key, gain change)
BUILD_IT_UP = [
    ('Concert Grand', 0, 0, 127, 0.0),
    ('Synth Bass', 0, 0, 47, -2.0),
    ('Warm Pad', 0, 0, 127, -6.0),
    ('Choir Aahs', 0, 48, 127, -6.0),
]
LAYER = {'piano': 0, 'bass': 1, 'pad': 2, 'choir': 3}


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


def main():
    sounds = ready_sounds()
    programs, index = [], {}
    for bank, names in BANKS:
        for n in names:
            if n not in sounds:
                sys.exit('no ready sound called %r in %s' % (n, BUILD))
            index[n] = len(programs)
            programs.append(program_of(sounds[n], group=bank))

    # Build It Up: four ready sounds' instruments in one sound, the grand's hall reverb on them all
    slots = []
    for ready, slot, lo, hi, gain in BUILD_IT_UP:
        s = copy.deepcopy(json.load(open(sounds[ready]))['program']['slots'][slot])
        s['lowKey'], s['highKey'] = lo, hi
        s['gainDb'] = round(s.get('gainDb', 0.0) + gain, 1)
        slots.append(s)
    hall = copy.deepcopy(json.load(open(sounds['Concert Grand']))['program']['effects'])
    index['Build It Up'] = len(programs)
    programs.append({'name': 'Build It Up', 'group': 'Songs', 'slots': slots, 'effects': hall, 'mappings': []})

    def go(sound):
        return [{'kind': 'program', 'input': 0, 'program': index[sound]}]

    def layers(*on):
        """A part of Build It Up: its sound, the named layers on and the rest off, the reverb on."""
        p = index['Build It Up']
        acts = go('Build It Up')
        for name, slot in LAYER.items():
            acts.append({'kind': 'instrument', 'input': 0, 'program': p, 'slot': slot, 'on': name in on, 'gainDb': 0.0})
        acts.append({'kind': 'effect', 'input': 0, 'program': p, 'chain': -1, 'effect': 0, 'on': True})
        return acts

    def song(name, bpm, notes, parts):
        """parts: (name, seconds, actions); the song starts on its first part's sound."""
        first = next(a['program'] for a in parts[0][2] if a['kind'] == 'program')
        return {'name': name, 'programs': [first], 'tempoBpm': bpm, 'notes': notes,
                'markers': [{'name': n, 'seconds': float(t), 'actions': a} for n, t, a in parts]}

    songs = [
        song('Sunday Morning', 72,
             'A slow ballad. The grand alone for the verses; the strings come in under it for the chorus.',
             [('Intro', 0, go('Concert Grand')), ('Verse', 16, go('Concert Grand')),
              ('Chorus', 48, go('Piano and Strings')), ('Verse 2', 80, go('Concert Grand')),
              ('Last Chorus', 112, go('Piano and Strings')), ('Ending', 144, go('Concert Grand'))]),
        song('Build It Up', 96,
             'One sound, four layers: piano, bass under the left hand, a pad, a choir above middle C. '
             'Each part turns layers on or off, so the song grows without changing sound.',
             [('Intro', 0, layers('piano')), ('Verse', 20, layers('piano', 'bass')),
              ('Chorus', 60, layers('piano', 'bass', 'pad', 'choir')), ('Bridge', 100, layers('pad', 'choir')),
              ('Last Chorus', 130, layers('piano', 'bass', 'pad', 'choir')), ('Ending', 170, layers('piano'))]),
        song('Friday Funk', 104,
             'Clavinet riff, Wurlitzer for the verses, synth brass stabs on the chorus, a lead for the solo.',
             [('Riff', 0, go('Clavinet')), ('Verse', 16, go('Wurlitzer')), ('Chorus', 48, go('Synth Brass')),
              ('Solo', 80, go('Classic Synth Lead')), ('Out', 112, go('Clavinet'))]),
        song('Gospel Sunday', 84,
             'Hammond for the call, piano with the bass in the left hand for the verses, the church organ to end.',
             [('Intro', 0, go('Hammond B3')), ('Verse', 16, go('Piano with Bass Split')),
              ('Chorus', 48, go('Hammond B3')), ('Ending', 96, go('Church Organ'))]),
        song('Night Drive', 118,
             'A warm pad to open, synth bass for the groove, string machine on the chorus, the lead on top.',
             [('Intro', 0, go('Warm Pad')), ('Groove', 16, go('Synth Bass')), ('Chorus', 48, go('Synth Strings')),
              ('Lead', 80, go('Classic Synth Lead')), ('Fade', 112, go('Warm Pad'))]),
        song('Late Show', 132,
             'Jazz trio feel: Rhodes with the bass in the left hand, tenor sax for the head and the solo.',
             [('Head', 0, go('Tenor Sax')), ('Comping', 32, go('Rhodes with Bass Split')),
              ('Sax Solo', 64, go('Tenor Sax')), ('Out Head', 96, go('Rhodes with Bass Split'))]),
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
    print('%s: %d sounds, %d songs' % (OUT, len(programs), len(songs)))


if __name__ == '__main__':
    main()
