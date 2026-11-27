#!/usr/bin/env python3
"""Makes Audition.stagerig.json: every candidate instrument as a program, to play
through and judge by ear. The keyboards and outputs come from your own setup;
nothing in that setup is changed.

    make-audition.py <your setup.json> <libraries dir> <VCSL dir> <out.json>
"""
import json, sys, copy, os

src, LIB, VCSL, out = sys.argv[1:5]
LIB, VCSL = os.path.abspath(LIB), os.path.abspath(VCSL)      # a setup needs whole paths
d = json.load(open(src))

def jhash(t):           # JUCE String::hashCode, as SamplerPluginFormat::describe uses
    r = 0
    for ch in t: r = (31 * r + ord(ch)) & 0xffffffff
    return '%x' % r

template = next(s for inp in d['inputs'] for p in inp['programs'] for s in p.get('slots', [])
                if 'format="SFZ"' in s.get('plugin', ''))

def sfz(path, **kw):
    assert os.path.isfile(path), path
    name = os.path.basename(path).rsplit('.', 1)[0]
    h = jhash(name.lower())
    s = copy.deepcopy(template)
    for k in ('state', 'soundName', 'soundFile'): s.pop(k, None)
    s.update(midiEffects=[], gainDb=0.0, lowKey=0, highKey=127)
    s['plugin'] = ('<?xml version="1.0" encoding="UTF-8"?> <PLUGIN name="%s" format="SFZ" category="Instrument|Sampler" '
                   'manufacturer="Sampled instrument" version="1" file="%s" uniqueId="%s" isInstrument="1" fileTime="0" '
                   'infoUpdateTime="0" numInputs="0" numOutputs="2" isShell="0" hasARAExtension="0" uid="%s"/>'
                   % (name.replace('&', '&amp;').replace('"', '&quot;'), path.replace('&', '&amp;').replace('"', '&quot;'), h, h))
    s.update(kw)
    return s

L = lambda *p: os.path.join(LIB, *p)
V = lambda *p: os.path.join(VCSL, *p)
VS = lambda f: L('vsco2-ce', 'x', 'VSCO-2-CE-1.1.0', f)

keys = [  # (program name, group, file)
    ('Accurate Salamander Grand', 'Pianos', L('accurate-salamander/x/sfz_live/Accurate-SalamanderGrandPiano_flat.Recommended.sfz')),
    ('Osiris Soft Piano', 'Pianos', L('osiris-piano/x/Osiris Piano/Programs/01-natural.sfz')),
    ('Upright Piano KW', 'Pianos', L('upright-kw/x/UprightPianoKW-20220221.sfz')),
    ('Old Honky-tonk Piano', 'Pianos', L('old-piano-fb/x/PianoFB SFZ+FLAC-20200401/PianoFB 20200401.sfz')),
    ('jRhodes Mark I', 'Electric pianos', L('jrhodes3d/x/jlearman.jRhodes3d-master/jRhodes3d-st.sfz')),
    ('Wurlitzer EP200', 'Electric pianos', L('greg-sullivan-epianos/x/GregSullivan.E-Pianos-master/Wurlitzer EP200/Wurlitzer EP200.sfz')),
    ('Yamaha CP-80', 'Electric pianos', L('greg-sullivan-epianos/x/GregSullivan.E-Pianos-master/CP80/CP80.sfz')),
    ('Pianet T', 'Electric pianos', L('greg-sullivan-epianos/x/GregSullivan.E-Pianos-master/Pianet T/Pianet T.sfz')),
    ('FM Electric Piano', 'Electric pianos', L('fm-piano1/x/FM-Piano1 SFZ+FLAC-20190916/FM-Piano1 20190916.sfz')),
    ('Pipe Organ', 'Organs', V('Aerophones/Edge-blown Aerophones/Pipe Organ - Loud.sfz')),
    ('Renaissance Organ', 'Organs', V("Aerophones/Edge-blown Aerophones/Renaissance Organ - Full.sfz")),
    ('Harpsichord (Flemish)', 'Keys', V("Chordophones/Zithers/Harpsichord, Flemish - Full.sfz")),
    ('Vibraphone', 'Mallets', V('Idiophones/Struck Idiophones/Vibraphone - Soft Mallets.sfz')),
    ('Marimba', 'Mallets', VS('Marimba.sfz')),
    ('Tubular Bells', 'Mallets', V('Idiophones/Struck Idiophones/Tubular Bells 1.sfz')),
    ('Button Accordion', 'Keys', L('button-accordion/x/Button Accordion HN SFZ+FLAC-20240329/PRESET Button Accordion HN tuned.sfz')),
    ('Harmonica', 'Keys', V('Aerophones/Free Aerophones/Harmonica-Hohner-Special20-F - Normal.sfz')),
]
band = [
    ('Violins', 'Strings', VS('ViolinEnsSusVib.sfz')),
    ('Cellos', 'Strings', VS('CelloEnsSusVib.sfz')),
    ('Strings (violins + cellos)', 'Strings', None),
    ('Harp', 'Strings', VS('Harp.sfz')),
    ('Trumpet', 'Brass', VS('TrumpetSusVib.sfz')),
    ('French Horn', 'Brass', VS('FHornSus.sfz')),
    ('Trombone', 'Brass', VS('TromboneSus.sfz')),
    ('Brass (trumpet + horn + trombone)', 'Brass', None),
    ('Flute', 'Woodwinds', VS('FluteSusVib.sfz')),
    ('Alto Sax (Weresax)', 'Woodwinds', L('weresax/x/Weresax/Programs/Sax1.sfz')),
    ('Electric Bass', 'Bass', L('black-and-blue-basses/x/Programs/04-babyblue_warm.sfz')),
    ('Upright Bass (Meatbass)', 'Bass', L('meatbass/x/Meatbass/Programs/pizz_basic.sfz')),
    ('Electric Guitar', 'Guitars', L('black-and-green-guitars/x/Programs/01-green_keyswitch.sfz')),
    ('Drums (Big Rusty)', 'Drums', L('big-rusty-drums/x/Programs/01-full.sfz')),
    ('Drums (Muldjord)', 'Drums', L('muldjord-kit/x/MuldjordKit SFZ+FLAC-20201018/MuldjordKit 20201018.sfz')),
]
layers = {
    'Strings (violins + cellos)': [sfz(VS('ViolinEnsSusVib.sfz'), lowKey=55), sfz(VS('CelloEnsSusVib.sfz'), highKey=72, gainDb=-3.0)],
    'Brass (trumpet + horn + trombone)': [sfz(VS('TrumpetSusVib.sfz'), lowKey=55), sfz(VS('FHornSus.sfz'), gainDb=-4.0),
                                          sfz(VS('TromboneSus.sfz'), highKey=67, gainDb=-2.0)],
}

def programs(lst):
    out = []
    for i, (name, group, f) in enumerate(lst):
        out.append({'name': name, 'group': group, 'effects': [], 'mappings': [], 'index': i,
                    'slots': layers[name] if f is None else [sfz(f)]})
    return out

def inp(base, progs):
    i = copy.deepcopy(base)
    i['programs'] = progs; i['currentProgram'] = 0
    return i

midi = [x for x in d['inputs'] if not x.get('audio') and not x.get('track') and x.get('midiDeviceName')]
d['inputs'] = [inp(midi[0], programs(keys)), inp(midi[1] if len(midi) > 1 else midi[0], programs(band))]
d['inputs'][0]['name'], d['inputs'][1]['name'] = 'Keys', 'Band'
d['songs'], d['sets'] = [], []
d['currentSet'], d['currentSongInSet'] = -1, -1
d['preloadAllPrograms'] = False
json.dump(d, open(out, 'w'), indent=1)
print('wrote', out, '-', len(keys), 'keys programs,', len(band), 'band programs')
