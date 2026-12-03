#!/usr/bin/env python3
"""Ready sounds made with the free plugins in StageRig Plugins: they go in the
pack's own Sounds folder, so a sound and the plugin it needs arrive together.

    plugin-sounds.py spec  <exports dir>     the export list for StageRig's EngineTest
    plugin-sounds.py write <exports dir>     the .stagerig-sound files, from its exports
    plugin-sounds.py write <exports dir> --level <probe log>     and level them first

tools/plugin-sound-exports holds the exports the pack is built from (with the
building computer's paths taken out); build-plugins.py writes the sounds from
it. To change a sound: change SOUNDS, export again, copy the new exports there.

The plugin's state for each sound comes from StageRig itself: EngineTest with
STAGERIG_TEST_EXPORT_SOUND=<spec> loads the plugin as on stage, chooses the
sound (a program of its own, a Surge .fxp, a DX7 cartridge's voice, or its default) and writes the slot
(see StageRig's Tests/EngineTest.cpp). Run it with LV2_PATH set to the pack's
lv2 folder. Levels are kept in levels.json with the sampled sounds', and found
the same way: EngineTest with STAGERIG_TEST_LEVELS=build/plugins.
"""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sounds import REVERBS

TOP = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PACK = os.path.join(TOP, 'build', 'plugins', 'StageRig Plugins')
LEVELS = os.path.join(TOP, 'tools', 'levels.json')
TARGET = -24.0
EXT = '.stagerig-sound'
SURGE = PACK + '/SurgeXTData/patches_factory/'
ZYN = 'LV2|http://zynaddsubfx.sourceforge.net'
SM = 'LV2|http://jpcima.sdf1.org/lv2/string-machine-mk2|'
SURGE_VST3 = 'VST3|' + PACK + '/vst3/Surge XT.vst3'
DEXED = 'VST3|' + PACK + '/vst3/Dexed.vst3|' + PACK + '/DX7 cartridges/Yamaha DX7 factory/'


def dx7(name, kind, about, cart, voice, rev):
    """A DX7 voice from a factory cartridge (tools/dx7.py), played by Dexed."""
    return (name, kind, about + ', on Dexed', DEXED + cart + '.syx:%d' % voice, rev)

# (name, kind, about, export line without its out file, reverb or None)
SOUNDS = [
    ('Clavinet', 'Pianos & Keys', 'A funky clavinet, from ZynAddSubFX',
     ZYN + '|olivers-100: 0025-Clavinoid.xiz', 'room'),
    ('Suitcase Electric Piano', 'Pianos & Keys', 'A soft suitcase electric piano, from Surge XT',
     SURGE_VST3 + '|' + SURGE + 'Keys/Soft Suitcase.fxp', None),
    ('Hammond B3', 'Organs', 'A tonewheel organ with drawbars and a Leslie, from setBfree',
     'LV2|http://gareus.org/oss/lv2/b_synth|', 'room'),
    ('Choir Aahs', 'Voices', 'A choir singing "aah", from ZynAddSubFX',
     ZYN + '|Choir and Voice: 0001-AHH Choir 1.xiz', 'hall'),
    ('Voice Oohs', 'Voices', 'Voices singing "ooh", from ZynAddSubFX',
     ZYN + '|Choir and Voice: 0004-Voice OOH.xiz', 'hall'),
    ('Synth Choir', 'Voices', 'A synthesized choir that opens up with the mod wheel, from Surge XT',
     SURGE_VST3 + '|' + SURGE + 'Pads/Synth Choir MW O-Ah.fxp', None),
    ('Warm Pad', 'Synths', 'A warm analog pad, from Surge XT',
     SURGE_VST3 + '|' + SURGE + 'Pads/MKS-70 Warm Pad.fxp', None),
    ('Synth Strings', 'Strings', 'Juno-60 style string machine, from Surge XT',
     SURGE_VST3 + '|' + SURGE + 'Polysynths/Juno-60 Strings.fxp', None),
    ('Synth Brass', 'Brass', 'Big eighties synth brass, from Surge XT',
     SURGE_VST3 + '|' + SURGE + 'Brass/JX-10 Double Brass.fxp', None),
    ('Synth Bass', 'Bass', 'A round synth bass, from Surge XT',
     SURGE_VST3 + '|' + SURGE + 'Basses/Bass 1.fxp', None),
    ('Classic Synth Lead', 'Synths', 'A classic analog lead, from Surge XT',
     SURGE_VST3 + '|' + SURGE + 'Leads/Classic Lead 1.fxp', None),
    ('String Machine', 'Strings', 'The 1970s string ensemble keyboard, its chorus and all, from String Machine',
     SM + "015-Full 4'+8' 1", 'hall'),
    ('Soft String Machine', 'Strings', 'The string machine softer and darker, for under a singer, from String Machine',
     SM + "013-Soft 8' Mid", 'hall'),
    ('Acid Bass', 'Bass', 'The TB-303 squelch, from JC303',
     'VST3|' + PACK + '/vst3/JC303.vst3|', None),
    # The Yamaha DX7's own voices, the ones heard on a thousand records
    dx7('DX7 Electric Piano', 'Pianos & Keys', 'E.PIANO 1, the DX7 electric piano of the eighties ballad', 'ROM1A Master', 11, 'room'),
    dx7('DX7 Electric Grand', 'Pianos & Keys', 'E.GRAND 1, the DX7 after a Yamaha CP-80', 'ROM3B Keyboard and Plucked', 2, 'room'),
    dx7('DX7 Clavinet', 'Pianos & Keys', 'CLAV 1, the DX7 clavinet', 'ROM1A Master', 20, None),
    dx7('DX7 Harpsichord', 'Pianos & Keys', 'HARPSICH 1, the DX7 harpsichord', 'ROM1A Master', 19, 'room'),
    dx7('DX7 Organ', 'Organs', 'E.ORGAN 1, the DX7 electric organ', 'ROM1A Master', 17, None),
    dx7('DX7 Bass', 'Bass', 'BASS 1, the DX7 slap-and-pluck bass', 'ROM1A Master', 15, None),
    dx7('DX7 Synth Bass', 'Bass', 'SYN-BASS 1, the DX7 synth bass', 'ROM2B Synth, Complex and Effects', 15, None),
    dx7('DX7 Brass', 'Brass', 'BRASS 1, the DX7 brass section', 'ROM1A Master', 1, 'room'),
    dx7('DX7 Synth Brass', 'Brass', 'SYNBRASS 1, the DX7 synth brass', 'ROM2B Synth, Complex and Effects', 9, 'room'),
    dx7('DX7 Strings', 'Strings', 'STRINGS 1, the DX7 strings', 'ROM1A Master', 4, 'hall'),
    dx7('DX7 Flute', 'Woodwinds', 'FLUTE 1, the DX7 flute', 'ROM1A Master', 24, 'room'),
    dx7('DX7 Harmonica', 'Woodwinds', 'HARMONICA1, the DX7 harmonica', 'ROM2A Orchestral and Percussive', 18, None),
    dx7('DX7 Tubular Bells', 'Mallets & Bells', 'TUB BELLS, the DX7 tubular bells', 'ROM1A Master', 26, 'hall'),
    dx7('DX7 Bells', 'Mallets & Bells', 'BELLS, the DX7 bells', 'ROM4A Orchestral and Percussive', 21, 'hall'),
    dx7('DX7 Marimba', 'Mallets & Bells', 'MARIMBA, the DX7 marimba', 'ROM1A Master', 22, 'room'),
    dx7('DX7 Vibraphone', 'Mallets & Bells', 'VIBE 1, the DX7 vibraphone', 'ROM1A Master', 21, 'room'),
    dx7('DX7 Glockenspiel', 'Mallets & Bells', 'GLOKENSPL, the DX7 glockenspiel', 'ROM2A Orchestral and Percussive', 22, 'hall'),
    dx7('DX7 Steel Drum', 'Mallets & Bells', 'STEEL DRUM, the DX7 steel drum', 'ROM1A Master', 27, 'room'),
    dx7('DX7 Koto', 'Guitars', 'KOTO, the DX7 koto', 'ROM1A Master', 23, 'room'),
    dx7('DX7 Synth Lead', 'Synths', 'SYN-LEAD 1, the DX7 synth lead', 'ROM1A Master', 14, None),
]


def out_file(exports, name):
    return os.path.join(exports, name + '.json')


def spec(exports):
    os.makedirs(exports, exist_ok=True)
    path = os.path.join(exports, 'spec.txt')
    with open(path, 'w') as f:
        f.write('# StageRig Plugins ready sounds: EngineTest STAGERIG_TEST_EXPORT_SOUND=%s\n' % path)
        for name, _, _, line, _ in SOUNDS:
            f.write('%s|%s\n' % (line, out_file(exports, name)))
    print(path)


def reverb(kind):
    return {'plugin': REVERBS[kind], 'state': '', 'bypassed': False}


def write(exports):
    levels = json.load(open(LEVELS)) if os.path.exists(LEVELS) else {}
    if '--level' in sys.argv:
        for line in open(sys.argv[sys.argv.index('--level') + 1], errors='replace'):
            if line.startswith('LEVEL '):
                _, db, path = line.rstrip('\n').split(' ', 2)
                name = os.path.basename(path)[:-len(EXT)]
                if '/StageRig Plugins/Sounds/' in path and float(db) > -150:
                    levels[name] = round(max(-12.0, min(12.0, levels.get(name, 0.0) + TARGET - float(db))), 1)
        json.dump(levels, open(LEVELS, 'w'), indent=1, sort_keys=True)
    here = os.path.join(PACK, 'Sounds')
    os.makedirs(here, exist_ok=True)
    for name, kind, about, _, rev in SOUNDS:
        e = json.load(open(out_file(exports, name)))
        slot = e['slot']
        # The export names the plugin by where it was on the building computer; StageRig
        # finds a VST3 by its uniqueId and an LV2 by its URI, so only the bundle's name stays
        # (and nobody's home folder goes into a release)
        slot['plugin'] = re.sub(r'file="([^"]*/)?([^"/]+\.(vst3|clap))"', r'file="\2"', slot['plugin'])
        slot['plugin'] = re.sub(r'(fileTime|infoUpdateTime)="[0-9a-f]+"', r'\1="0"', slot['plugin'])
        assert os.path.expanduser('~') not in json.dumps(slot), name
        slot['gainDb'] = round(slot.get('gainDb', 0.0) + levels.get(name, 0.0), 1)
        program = {'name': name, 'slots': [slot], 'effects': [reverb(rev)] if rev else [], 'mappings': []}
        sound = {'stagerigSound': 1, 'name': name, 'kind': kind, 'about': about, 'program': program}
        with open(os.path.join(here, name + EXT), 'w') as f:
            json.dump(sound, f, indent=1)
    print('wrote', len(SOUNDS), 'sounds in', here)


if __name__ == '__main__':
    {'spec': spec, 'write': write}[sys.argv[1]](os.path.abspath(sys.argv[2]))
