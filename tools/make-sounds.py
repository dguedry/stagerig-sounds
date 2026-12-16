#!/usr/bin/env python3
"""Writes the ready sounds into the built packs, a Sounds folder in each.

    make-sounds.py <build dir>                        write them, with levels.json
    make-sounds.py <build dir> --level <probe log>    set levels.json from a level probe, then write

The probe and what is done with it: levels.py.
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sounds import SOUNDS, REVERBS, CALF
import levels as lv

BUILD = os.path.abspath(sys.argv[1])
EXT = lv.EXT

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

levels = lv.take(sys.argv[sys.argv.index('--level') + 1]) if '--level' in sys.argv else lv.read()

count = 0
for pack, name, kind, about, layers, rev in SOUNDS:
    here = os.path.join(BUILD, pack, 'Sounds')
    os.makedirs(here, exist_ok=True)
    slots = [sfz_slot(p, here, lo, hi, g) for p, lo, hi, g in layers]
    lv.turn(slots, levels.get(name, 0.0))
    program = {'name': name, 'slots': slots,
               'effects': [reverb(rev)] if rev else [], 'mappings': []}
    sound = {'stagerigSound': 1, 'name': name, 'kind': kind, 'about': about, 'program': program}
    with open(os.path.join(here, name + EXT), 'w') as f:
        json.dump(sound, f, indent=1)
    count += 1
print('wrote', count, 'sounds;', len(levels), 'levelled')
