#!/usr/bin/env python3
"""Writes the ready sounds into the built packs, a Sounds folder in each.

    make-sounds.py <build dir>                        write them, with levels.json
    make-sounds.py <build dir> --level <probe log>    set levels.json from a level probe, then write

The probe is StageRig's EngineTest with STAGERIG_TEST_LEVELS=<build dir>: it
plays every sound the same way and prints "LEVEL <dB> <file>". Each sound is
then turned up or down to TARGET, and the change kept in levels.json, so a
rebuild keeps it.
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sounds import SOUNDS, REVERBS, CALF

BUILD = os.path.abspath(sys.argv[1])
LEVELS = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'levels.json')
TARGET = -24.0          # dB, the chord's average power, as the probe plays it
EXT = '.stagerig-sound'

def jhash(t):           # JUCE String::hashCode, as SamplerPluginFormat::describe uses
    r = 0
    for ch in t: r = (31 * r + ord(ch)) & 0xffffffff
    return '%x' % r

def esc(t): return t.replace('&', '&amp;').replace('"', '&quot;').replace('<', '&lt;')

def sfz_slot(path, here, lo, hi, gain):
    full = os.path.join(BUILD, path)
    assert os.path.isfile(full), full
    name = os.path.basename(path)[:-4]
    h = jhash(name.lower())
    xml = ('<?xml version="1.0" encoding="UTF-8"?> <PLUGIN name="%s" descriptiveName="%s" format="SFZ" category="Instrument|Sampler" '
           'manufacturer="Sampled instrument" version="1" file="%s" uniqueId="%s" isInstrument="1" fileTime="0" infoUpdateTime="0" '
           'numInputs="0" numOutputs="2" isShell="0" hasARAExtension="0" uid="%s"/>'
           % (esc(name), esc(name), esc(os.path.relpath(full, here)), h, h))
    return {'plugin': xml, 'state': '', 'enabled': True, 'gainDb': round(gain, 1), 'lowKey': lo, 'highKey': hi,
            'midiEffects': [], 'effects': []}

def reverb(kind):
    return {'plugin': REVERBS[kind], 'state': '', 'bypassed': False,
            'orElse': [{'plugin': CALF, 'state': '', 'bypassed': False}]}

levels = json.load(open(LEVELS)) if os.path.exists(LEVELS) else {}
if '--level' in sys.argv:
    for line in open(sys.argv[sys.argv.index('--level') + 1], errors='replace'):
        if line.startswith('LEVEL '):
            _, db, path = line.rstrip('\n').split(' ', 2)
            name = os.path.basename(path)[:-len(EXT)]
            if float(db) > -150:
                levels[name] = round(max(-12.0, min(12.0, levels.get(name, 0.0) + TARGET - float(db))), 1)
    json.dump(levels, open(LEVELS, 'w'), indent=1, sort_keys=True)

count = 0
for pack, name, kind, about, layers, rev in SOUNDS:
    here = os.path.join(BUILD, pack, 'Sounds')
    os.makedirs(here, exist_ok=True)
    trim = levels.get(name, 0.0)
    program = {'name': name, 'slots': [sfz_slot(p, here, lo, hi, g + trim) for p, lo, hi, g in layers],
               'effects': [reverb(rev)] if rev else [], 'mappings': []}
    sound = {'stagerigSound': 1, 'name': name, 'kind': kind, 'about': about, 'program': program}
    with open(os.path.join(here, name + EXT), 'w') as f:
        json.dump(sound, f, indent=1)
    count += 1
print('wrote', count, 'sounds;', len(levels), 'levelled')
