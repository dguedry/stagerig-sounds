#!/usr/bin/env python3
"""The ready sounds on Ultramaster KR-106, Dussek, Weidinger, Aeolus and Six Sines, made
without StageRig: writes their exports into tools/plugin-sound-exports, where
plugin-sounds.py takes them from (its OWN| sounds).

    xvfb-run -a python3 tools/offline-sounds.py <six-sines source folder> <kr106 source folder> [<wav folder>]

It needs pedalboard, numpy and soundfile (pip), and the pack staged once
(tools/build-plugins.py). Each VST3 is loaded, given its sound (a program of
the KR-106's, Dussek's instrument, Aeolus's stops), and its state kept as a
JUCE host keeps it, which is how StageRig does. Six Sines is a CLAP whose
state is its patch file, so its patches are taken as they are, from its
source. With a wav folder, each VST3 sound is also played there, the chord
EngineTest's level probe plays, and "LEVEL <dB> <file>" printed for
plugin-sounds.py --level (before the reverb)."""

import importlib, importlib.util, json, math, os, re, struct, subprocess, sys, time
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
PACK = TOOLS.parent / 'build' / 'plugins' / 'StageRig Plugins'
EXPORTS = TOOLS / 'plugin-sound-exports'
spec = importlib.util.spec_from_file_location('plugin_sounds', TOOLS / 'plugin-sounds.py')
ps = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ps)

KR106 = {'Juno Strings': 'B11 Strings', 'Juno Moving Strings': 'A15 Moving Strings', 'Juno Pad': 'A68 Synth Pad',
         'Juno Choir': 'A17 Choir', 'Juno Brass': 'A11 Brass', 'Juno Electric Piano': 'A27 E Piano I',
         'Juno Clavinet': 'A62 Clav.', 'Juno Organ': 'A21 Organ I', 'Juno Bass': 'A48 Synth Bass I', 'Juno Lead': 'A51 Lead I'}
DUSSEK = {'Modelled Grand Piano': ('grand_a', 'Grand A'), 'Modelled Upright Piano': ('upright_a', 'Upright A'),
          'Modelled Harpsichord': ('flemish', 'Harpsichord B'), 'Modelled Clavichord': ('clavichord', 'Clavichord'),
          'Modelled Concert Harp': ('harp', 'Harp A'), 'Modelled Celtic Harp': ('leverharp', 'Harp B'),
          'Modelled Vibraphone': ('vibraphone', 'Vibraphone'), 'Modelled Marimba': ('marimba', 'Marimba')}
# Weidinger's blown instruments (Dussek's second plugin, built from the same source): each a
# player who slurs keys that overlap and tongues the rest, a chord a section of up to six
WEIDINGER = {'Modelled Trumpet': ('trumpet', 'Trumpet'), 'Modelled French Horn': ('horn', 'Horn'),
             'Modelled Trombone': ('tenor_trombone', 'Tenor trombone'), 'Modelled Bass Trombone': ('bass_trombone', 'Bass trombone'),
             'Modelled Tuba': ('tuba', 'Tuba'), 'Modelled Clarinet': ('clarinet', 'Clarinet'),
             'Modelled Alto Sax': ('alto_sax', 'Alto Saxophone')}
# the reeds: no growl or flutter (the lips' alone)
REEDS = ('Modelled Clarinet', 'Modelled Alto Sax')


def brass_effects():
    """Before a blown instrument's hall: an equaliser for its Brightness knob (a high shelf and a wide band over it,
    because the knob moves a level in a straight line and one shelf alone would cut far more than it lifts) and a
    transient shaper for its Attack knob."""
    clav = importlib.import_module('clav')            # its Calf effect writer
    eq = clav.Fx('Equalizer5Band', 'Calf Equalizer 5 Band', 'Equaliser Plugin', hs_active=1, hs_freq=2500.0, hs_level=1.0,
                 p3_active=1, p3_freq=6000.0, p3_q=0.6, p3_level=1.0)
    shaper = clav.Fx('TransientDesigner', 'Calf Transient Designer', 'Dynamics Plugin', attack_boost=0.0)
    return clav, eq, shaper


def brass_panel(name):
    """A blown instrument's knobs: -1000 is the instrument, 0 the equaliser, 1 the transient shaper, 2 the hall.
    The reeds (the clarinet, the alto) have no growl or flutter."""
    I = -1000
    clav, eq, shaper = brass_effects()
    t = lambda fx, index, symbol, lo, hi: (lambda d: (index, '', d['paramName'], d['min'], d['max']))(fx.target(index, symbol, lo, hi))
    knobs = [('Brightness', 0.5, [t(eq, 0, 'hs_level', 0.35, 1.65), t(eq, 0, 'p3_level', 0.6, 1.4)]),
             # softer to the left, harder to the right; as played where it starts
             ('Attack', round(1.0 / 1.3, 4), [t(shaper, 1, 'attack_boost', -1.0, 0.3)]),
             ('Vibrato', 0.0, [(I, '', 'Vibrato', 0.01, 1.0)]),
             ('Air', 0.0, [(I, '', 'Air added', 0.0, 1.0)])]
    if name not in REEDS:
        knobs += [('Growl', 0.0, [(I, '', 'Growl', 0.0, 1.0)]),
                  ('Flutter', 0.0, [(I, '', 'Flutter', 0.0, 1.0)])]
    # Solo: one player, the last key wins, so a key tapped over a held one is a lip trill at any speed
    knobs += [('Solo', 0.0, [(I, '', 'Solo', 0.0, 1.0)]),
              ('Touch range', 0.5, [(I, '', 'Dynamics', (30 - 10) / 60, (60 - 10) / 60)]),
              ('Hall', 0.4, [(2, 'sym:late_level', 'Late Level', 0.0, 0.5), (2, 'sym:early_level', 'Early Level', 0.0, 0.25)]),
              ('Hall on', 1.0, [(2, '#on', 'on / off', 0.0, 1.0)])]
    out = []
    for n, value, targets in knobs:
        k = {'name': n, 'value': round(value, 4), 'slot': -1,
             'targets': [{'effect': e, 'paramId': i, 'paramName': pn, 'min': round(lo, 4), 'max': round(hi, 4)} for e, i, pn, lo, hi in targets]}
        if n in ('Hall on', 'Solo'): k['switch'] = True
        out.append(k)
    return out


def weidinger(folder=None):
    p, plugin, stable = vst3('weidinger.vst3', 'Christian Friedrich Coors', '0.5.1')
    start = p.raw_state
    for name, (folder_name, label) in WEIDINGER.items():
        assert (PACK / 'vst3/weidinger.vst3/Contents/Resources/instruments' / folder_name).is_dir(), folder_name
        c = component(start)
        assert c.count(b'\0instrument\0trumpet\0') == 1
        c = c.replace(b'\0instrument\0trumpet\0', b'\0instrument\0' + folder_name.encode() + b'\0')
        # Vibrato at 0 hands it to the virtual player, who shakes every held note (24 cents, 3 dB on the trumpet);
        # 1 % keeps the note still until the knob is turned
        assert c.count(b'\0brass_vibrato\x000\0') == 1
        c = c.replace(b'\0brass_vibrato\x000\0', b'\0brass_vibrato\x001\0')
        state = with_component(start, c)
        p.raw_state = state
        clav, eq, shaper = brass_effects()
        # the mod wheel is the vibrato: Weidinger's own tie has it add air, and its vibrato on CC 70. From 1, not 0: at 0
        # the virtual player's vibrato comes back
        wheel = [{'kind': 'controller', 'from': 1, 'to': 70, 'low': 1, 'high': 127, 'bypassed': False}]
        export(name, plugin, stable, state, label, panel=brass_panel(name), effects=clav.effects([eq, shaper]), midi=wheel)
        # a reset has Weidinger build its players again, and they are silent until it has
        if folder: play(p, name, folder, keys=BRASS_KEYS[folder_name], reset=False)


# the chord the level probe plays, inside each one's range
BRASS_KEYS = {'trumpet': (60, 64, 67, 72), 'horn': (48, 55, 60, 64), 'tenor_trombone': (43, 48, 52, 55),
              'bass_trombone': (36, 43, 48, 52), 'tuba': (31, 36, 43, 48), 'clarinet': (55, 60, 64, 67),
              'alto_sax': (57, 61, 64, 69)}


# StageRig Piano: Dussek's Grand K as the recording's microphones hear it, a mint piano, a fuller bass,
# more ringing-along, the felt as shipped and the middle's hammers 4 dB softer (Mid hardness,
# dussek.patch). After it an equaliser, fitted to what StageRig plays (its engine, the Room off) against
# the Salamander grand's layers at the velocities its own sfz plays them: C3, C4, C5, C6 at seven
# velocities, the first 0.3 s and 0.3-1.5 s, octave bands from 250 Hz. Until Sounds 1.27 the felt's
# exponent rose up the keyboard and Bass hardness was 10 dB: loud notes 4 to 6 dB strong from 1.5 to
# 6 kHz and every velocity 4 to 12 dB strong over 6 kHz (tinny), soft ones short at 3-6 kHz. Now 1 kHz
# up 3 dB and a shelf 12 dB down over 6.5 kHz: median gap 6.2 dB then, 5.1 now. (A fit to midi2wav's
# renders came out different, and worse in StageRig: its renders of Grand K have far weaker 2nd and 3rd
# harmonics in the tenor than the plugin plays. Fit to the engine.)
# Sounds 1.28: loud notes without brilliance. Against the Salamander the top (6-12 kHz) rose 9 dB less
# from mezzo-forte to fortissimo, and soft notes were 12 dB too bright there: too little hammer in the
# touch. The felt's exponent is up 0.75 on every key (the hammer hardens the harder it strikes), and the
# equaliser fitted again: 350 Hz down 3, 1 kHz up 3, 4.3 kHz down 3, the shelf 10 dB down over 6.5 kHz.
# Now soft and mezzo notes within 2 dB at the top and loud ones 3 to 5 dB over: some 16 dB more contrast.
# Sounds 1.29: loud notes ring with their overtones. The shelf over 6.5 kHz took 10 dB off what a hard
# strike adds; hard notes' 1-8 kHz died 5-10 dB faster than the Salamander's over their first two seconds
# (from C2 to C5), and the model's partials decay 2-5 dB/s faster. Now the shelf 5 dB down (the Brilliance
# knob, 14 dB down to none), the phantom partials (Dussek's tension modulation, the bass's ring on a hard
# strike, C2-C3) at 25 % (the Harmonics knob, to 100 %; at 50 % a hard C2 stood 4 dB over its
# neighbours) and the Sustain at 115 % (no knob: it rebuilds the notes). Level 0.3 dB down.
# Sounds 1.35: one piano over the whole keyboard. Grand K itself (dussek.sh) now carries the balance of
# its registers, so no knob has to: Mid hardness starts at none, the equaliser only warms it (170 Hz up 2,
# the Warmth knob) and trims its top, and the image is 2.5 dB narrower (after the room, the Width knob).
# StageRig Piano's hammers are 3 dB softer on every key, StageRig Grand's as built.
PIANO_EQ = dict(p1_freq=170.0, p1_db=2.0, p1_q=0.9, p2_freq=1000.0, p2_db=1.5, p2_q=1.3, p3_freq=4300.0, p3_db=-4.0, p3_q=1.0,
                hs_freq=6500.0, hs_db=-5.0)
WIDTH_DB = -2.5
SOFTER = -3                            # StageRig Piano's Hammer hardness (dB)
BRILLIANCE_DB = (-14.0, 0.0)          # the Brilliance knob's shelf, as gain (Calf's port is linear in it)
WARMTH_DB = (-4.0, 8.0)               # the Warmth knob's peak at 170 Hz, the Width knob's sides (as gain too)
WIDTHS_DB = (-12.0, 3.0)
PIANO = {'mid_hardness': '0', 'instrument': 'grand_k', 'mic_position': '0', 'board_bass': '14.346', 'condition': '0', 'variation': '100', 'restrike': '1',
         'sympathetic': '150', 'bass_hardness': '0', 'felt': 'p:21=0.75', 'phantom': '25', 'sustain': '115'}


def piano_panel(hard=0.0):
    """Its knobs: (name, where it starts, [(effect, id, parameter, from, to)]); -1000 is the instrument,
    0 the equaliser, 1 the room reverb. Dussek's parameters by name, each over part of its range."""
    def part(lo, hi, a, b): return ((a - lo) / (hi - lo), (b - lo) / (hi - lo))
    def at(lo, hi, v): return (v - lo) / (hi - lo)
    I = -1000
    def g(db): return 10 ** (db / 20)
    def calf_gain(db): return (g(db) - 0.015625) / (64 - 0.015625)      # Calf's port 0.015625-64, as 0-1
    knobs = [('Brightness', at(-6, 6, hard), [(I, '', 'Hammer hardness') + part(-24, 24, -6, 6)]),
             ('Sparkle', 0.5, [(I, '', 'Bass hardness') + part(-24, 24, -10, 10)]),
             ('Mid brightness', at(-12, 6, 0), [(I, '', 'Mid hardness') + part(-24, 24, -12, 6)]),
             ('Hammer thump', at(-12, 8, 0), [(I, '', 'Action knock') + part(-40, 12, -12, 8)]),
             ('Bass', at(0, 18, float(PIANO['board_bass'])), [(I, '', 'Bass') + part(-12, 24, 0, 18)]),
             # the voicing along the keys (dussek.patch): the low and the high keys' loudness, the
             # hammer's thump towards the top and how dull or clicky it is
             ('Bass level', 0.5, [(I, '', 'Bass level') + part(-12, 12, -9, 9)]),
             ('Treble level', 0.5, [(I, '', 'Treble level') + part(-12, 12, -9, 9)]),
             ('Treble thump', 0.5, [(I, '', 'Treble knock') + part(-24, 24, -18, 18)]),
             ('Thump tone', 0.5, [(I, '', 'Knock tone') + part(-2, 2, -1.5, 1.5)]),
             ('Resonance', 0.5, [(I, '', 'Sympathetic resonance', 0.0, 1.0)]),
             ('Pedal ring', at(-20, 12, -10), [(I, '', 'Pedal ring') + part(-40, 12, -20, 12)]),
             ('Touch range', 0.5, [(I, '', 'Dynamics') + part(10, 70, 30, 60)]),
             # how much top a hard strike keeps (the equaliser's shelf) and how the bass rings with
             # overtones when struck hard (phantom partials)
             ('Brilliance', (g(PIANO_EQ['hs_db']) - g(BRILLIANCE_DB[0])) / (g(BRILLIANCE_DB[1]) - g(BRILLIANCE_DB[0])),
              [(0, 'sym:hs_level', 'Level H', calf_gain(BRILLIANCE_DB[0]), calf_gain(BRILLIANCE_DB[1]))]),
             ('Harmonics', at(0, 100, float(PIANO['phantom'])), [(I, '', 'Phantom partials', 0.0, 1.0)]),
             ('Warmth', at(g(WARMTH_DB[0]), g(WARMTH_DB[1]), g(PIANO_EQ['p1_db'])),
              [(0, 'sym:p1_level', 'Level 1', calf_gain(WARMTH_DB[0]), calf_gain(WARMTH_DB[1]))]),
             ('Width', at(g(WIDTHS_DB[0]), g(WIDTHS_DB[1]), g(WIDTH_DB)),
              [(2, 'sym:slev', 'S Level', calf_gain(WIDTHS_DB[0]), calf_gain(WIDTHS_DB[1]))]),
             ('Room', 0.4, [(1, 'sym:late_level', 'Late Level', 0.0, 0.5), (1, 'sym:early_level', 'Early Level', 0.0, 0.25)]),
             ('Room on', 1.0, [(1, '#on', 'on / off', 0.0, 1.0)])]
    out = []
    for name, value, targets in knobs:
        k = {'name': name, 'value': round(value, 4), 'slot': -1,
             'targets': [{'effect': e, 'paramId': i, 'paramName': n, 'min': round(lo, 6), 'max': round(hi, 6)} for e, i, n, lo, hi in targets]}
        if name == 'Room on': k['switch'] = True
        out.append(k)
    return out


def set_keys(c, values):
    """Dussek's state is key, value, key, value... with a zero byte between: `values` put into it."""
    parts = c.split(b'\0')
    for k, v in values.items():
        i = [j for j, x in enumerate(parts) if x == k.encode() and j % 2 == 1]
        assert len(i) == 1, (k, i)
        parts[i[0] + 1] = str(v).encode()
    return b'\0'.join(parts)


def stagerig_piano(folder=None):
    p, plugin, stable = vst3('dussek.vst3', 'Christian Friedrich Coors', '0.5.1')
    assert (PACK / 'vst3/dussek.vst3/Contents/Resources/instruments/grand_k').is_dir()
    assert (PACK / 'vst3/dussek.vst3/Contents/Resources/instruments/grand_l').is_dir()
    start = p.raw_state
    state = with_component(start, set_keys(component(start), {**PIANO, 'hammer_hardness': str(SOFTER)}))
    p.raw_state = state
    import importlib
    clav = importlib.import_module('clav')            # its Calf effect writer
    q = PIANO_EQ
    eq = clav.Fx('Equalizer5Band', 'Calf Equalizer 5 Band', 'Equaliser Plugin', p1_active=1, p1_freq=q['p1_freq'], p1_level=clav.db(q['p1_db']),
                 p1_q=q['p1_q'], p2_active=1, p2_freq=q['p2_freq'], p2_level=clav.db(q['p2_db']), p2_q=q['p2_q'],
                 p3_active=1, p3_freq=q['p3_freq'], p3_level=clav.db(q['p3_db']), p3_q=q['p3_q'],
                 hs_active=1, hs_freq=q['hs_freq'], hs_level=clav.db(q['hs_db']))
    width = clav.effects([clav.Fx('StereoTools', 'Calf Stereo Tools', 'Spatial Plugin', slev=clav.db(WIDTH_DB))])
    export('StageRig Piano', plugin, stable, state, 'Grand K', panel=piano_panel(SOFTER), effects=clav.effects([eq]), after=width)
    if folder: play(p, 'StageRig Piano', folder)
    # StageRig Grand: the same piano, its hammers as built
    grand = with_component(start, set_keys(component(start), PIANO))
    p.raw_state = grand
    export('StageRig Grand', plugin, stable, grand, 'Grand K', panel=piano_panel(), effects=clav.effects([eq]), after=width)
    if folder: play(p, 'StageRig Grand', folder)
    # StageRig Grand 2: Grand L, every key set one by one (no variation: it would move the strike points)
    two = with_component(start, set_keys(component(start), {**PIANO, 'instrument': 'grand_l', 'variation': '0'}))
    p.raw_state = two
    export('StageRig Grand 2', plugin, stable, two, 'Grand L', panel=piano_panel(), effects=clav.effects([eq]), after=width)
    if folder: play(p, 'StageRig Grand 2', folder)


MASTER = 0.2        # the KR-106's master volume
# (division, stop) as Aeolus names them; divisions 0-3 are Manual III, II, I and Pedal
AEOLUS = {'Pipe Organ Full': [(2, 'Double Open Diapason\n16'), (2, 'Open Diapason\n8'), (2, 'Principal\n4'), (2, 'Twelfth\n2 2/3'),
                              (2, 'Fifteenth\n2'), (2, 'Mixture\nIII'), (2, 'Trumpet\n8'), (1, 'Open Diapason\n8'), (1, 'Principal\n4')],
          'Pipe Organ Principals': [(2, 'Open Diapason\n8'), (2, 'Principal\n4'), (2, 'Fifteenth\n2')],
          'Pipe Organ Flutes': [(0, 'Stopt Diapason\n8'), (0, 'Flute Dolce\n4')],
          'Pipe Organ Celeste': [(0, 'Suabile\n8'), (0, 'Celeste\n8'), (0, 'Violin\n8')],
          'Pipe Organ Trumpet': [(2, 'Trumpet\n8'), (2, 'Open Diapason\n8')]}
SIX_SINES = {'Six Sines Electric Piano': 'Keys/EP 4', 'Six Sines Organ': 'Keys/Organ', 'Six Sines Marimba': 'Mallets/Bubblegum Marimba',
             'Six Sines Bell Pad': 'Bells/Bell Pad', 'Six Sines Pad': 'Pads/OST Pad', 'Six Sines Strings': 'Strings/Familiar Strings',
             'Six Sines Bass': 'Bass/Classic 4op Bass'}


def jhash(t):           # JUCE String::hashCode
    r = 0
    for ch in t: r = (31 * r + ord(ch)) & 0xffffffff
    return '%x' % r


def description(name, fmt, maker, version, file, uid):
    return ('<?xml version="1.0" encoding="UTF-8"?> <PLUGIN name="%s" format="%s" category="Instrument" manufacturer="%s" version="%s" '
            'file="%s" uniqueId="%s" isInstrument="1" fileTime="0" infoUpdateTime="0" numInputs="0" numOutputs="2" isShell="0" '
            'hasARAExtension="0" uid="%s"/>' % (name, fmt, maker, version, file, uid, uid))


def export(name, plugin, stable, state, sound, panel=None, effects=None, midi=None, after=None):
    slot = {'plugin': plugin, 'state': ps.b64_encode(state), 'enabled': True, 'gainDb': 0.0, 'lowKey': 0, 'highKey': 127,
            'midiEffects': midi or [], 'effects': [], 'stableId': stable, 'soundName': sound}
    (EXPORTS / (name + '.json')).write_text(json.dumps(dict({'slot': slot, 'stableId': stable, 'soundName': sound},
                                                            **({'panel': panel} if panel else {}),
                                                            **({'effects': effects} if effects else {}), **({'after': after} if after else {})), indent=1))


def vst3(bundle, maker, version):
    from pedalboard import load_plugin
    out = subprocess.run([sys.executable, '-I', str(TOOLS / 'vst3ids.py'), str(PACK / 'vst3' / bundle)], capture_output=True, text=True)
    stable, name = next(l for l in out.stdout.splitlines() if l.startswith('vst3:')).split(' ', 1)
    return (load_plugin(str(PACK / 'vst3' / bundle), initialization_timeout=0.5),
            description(name, 'VST3', maker, version, bundle, stable[5:]), stable)


def component(state):
    outer, _ = ps.xml_chunk(state)
    return ps.b64_decode(re.search(r'<IComponent>([^<]*)</IComponent>', outer).group(1))


def with_component(state, data):
    """The state with `data` as the plugin's own part; its window's part goes, so the plugin sets that from this."""
    outer, rest = ps.xml_chunk(state)
    outer = re.sub(r'<IEditController>[^<]*</IEditController>', '', outer)
    return ps.to_chunk(re.sub(r'<IComponent>[^<]*</IComponent>', lambda m: '<IComponent>' + ps.b64_encode(data) + '</IComponent>', outer), rest)


def kr106_patches(source):
    """The Juno-106 bank of the KR-106's KR106_Presets_JUCE.h: its numbers in the plugin's parameter order."""
    text = (source / 'Source' / 'KR106_Presets_JUCE.h').read_text()
    found = re.findall(r'\{"([^"]+)", \{([-0-9, ]+)\}\}', text)
    assert len(found) == 256
    return {name: [int(v) for v in values.split(',')] for name, values in found[128:]}


def kr106_state(c, values):
    """The KR-106's state with a patch in it, as its setCurrentProgram puts it there: a
    count, then each parameter as a float. A slider's 0-127 is 0-1; a switch is its number."""
    count, = struct.unpack_from('<i', c)
    now = list(struct.unpack_from('<%df' % count, c, 4))
    for i in list(range(3, 20)) + list(range(23, 29)) + list(range(32, 36)):   # what a patch sets: not the bender, arpeggio, hold or volume
        now[i] = float(values[i]) if i == 9 or i >= 23 else values[i] / 127
    t = values[5] / 127                     # vibrato depth: where the slider stands for that number (its dcoLfoDepth106_inverseTaper)
    now[5] = t if t in (0, 1) else (5 * t - 1 + math.sqrt((1 - 5 * t) ** 2 + 20 * t * t)) / (10 * t)
    now[6] = min(1.0, values[6] / 105)      # the Juno-106's pulse width stops at 105
    now[29] = float(values[29])             # the octave switch
    now[44] = MASTER                        # it is very loud as it comes
    return c[:4] + struct.pack('<%df' % count, *now) + c[4 + 4 * count:]


def play(p, name, folder, keys=(48, 60, 64, 67), reset=True):
    import numpy as np, soundfile
    from mido import Message
    for _ in range(4):          # Dussek builds an instrument in the background and takes it as it plays
        p([], duration=0.3, sample_rate=48000, reset=reset)
        time.sleep(0.5)
    a = p([Message('note_on', note=n, velocity=90, time=0.0) for n in keys] + [Message('note_off', note=n, time=3.0) for n in keys],
          duration=5, sample_rate=48000, buffer_size=256, reset=reset)
    power = (a ** 2).mean(axis=0)
    total = np.concatenate([[0.0], np.cumsum(power[:int(1.5 * 48000)])])
    w = int(0.4 * 48000)
    best = (total[w:] - total[:-w]).max() / w
    soundfile.write(os.path.join(folder, name + '.wav'), a.T, 48000, subtype='FLOAT')
    say(name, best)


def say(name, power):
    print('LEVEL %.1f %s' % (10 * math.log10(power + 1e-20), PACK / 'Sounds' / (name + '.stagerig-sound')), flush=True)


def main():
    six = Path(sys.argv[1]) / 'resources' / 'factory_patches'
    patches = kr106_patches(Path(sys.argv[2]))
    folder = sys.argv[3] if len(sys.argv) > 3 else None

    p, plugin, stable = vst3('Ultramaster KR-106.vst3', 'Kayrock', '2.5.13')
    start = p.raw_state
    for name, program in KR106.items():
        state = with_component(start, kr106_state(component(start), patches[program]))
        p.raw_state = state
        export(name, plugin, stable, state, program[4:])
        if folder: play(p, name, folder)

    p, plugin, stable = vst3('dussek.vst3', 'Christian Friedrich Coors', '0.5.1')
    start = p.raw_state
    for name, (folder_name, label) in DUSSEK.items():
        assert (PACK / 'vst3/dussek.vst3/Contents/Resources/instruments' / folder_name).is_dir(), folder_name
        c = component(start)
        assert c.count(b'\xfeinstrument\xfegrand_a\xfe') + c.count(b'\0instrument\0grand_a\0') == 1
        c = c.replace(b'\0instrument\0grand_a\0', b'\0instrument\0' + folder_name.encode() + b'\0').replace(
            b'\xfeinstrument\xfegrand_a\xfe', b'\xfeinstrument\xfe' + folder_name.encode() + b'\xfe')
        state = with_component(start, c)
        p.raw_state = state
        export(name, plugin, stable, state, label)
        if folder: play(p, name, folder)
    stagerig_piano(folder)
    weidinger(folder)

    p, plugin, stable = vst3('Aeolus.vst3', 'Arthur Benilov', '0.3.0')
    start = p.raw_state
    for name, stops in AEOLUS.items():
        c = component(start)
        end = c.index(b'\0')
        organ = json.loads(c[:end])
        for division, stop in stops:
            next(s for s in organ['divisions'][division]['stops'] if s['name'] == stop)['enabled'] = True
        next(v for v in organ['parameters'] if v['id'] == 'volume')['value'] = 0.2     # as loud as the rest, whatever is drawn
        state = with_component(start, json.dumps(organ).encode() + c[end:])
        p.raw_state = state
        export(name, plugin, stable, state, name)
        if folder: play(p, name, folder)

    clap = 'org.baconpaul.six-sines'
    plugin = description('Six Sines', 'CLAP', 'BaconPaul', '1.2.1', 'Six Sines.clap|' + clap, jhash(clap))
    for name, patch in SIX_SINES.items():
        export(name, plugin, 'clap:' + clap, (six / (patch + '.sxsnp')).read_bytes(), patch.split('/')[1])
    sys.stdout.flush()
    os._exit(0)         # some of these do not like being closed


if __name__ == '__main__':
    if sys.argv[1:2] == ['piano']:          # offline-sounds.py piano [folder]: StageRig Piano alone
        stagerig_piano(sys.argv[2] if len(sys.argv) > 2 else None)
        sys.stdout.flush()
        os._exit(0)
    if sys.argv[1:2] == ['brass']:        # offline-sounds.py brass [folder]: Weidinger's alone
        weidinger(sys.argv[2] if len(sys.argv) > 2 else None)
        sys.stdout.flush()
        os._exit(0)
    main()
