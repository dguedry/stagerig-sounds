#!/usr/bin/env python3
"""The two modelled clavinets: Modelled Clavinet, plain, and Superstition Clav, funk with bite.

    tools/clav.py                 writes their exports into tools/plugin-sound-exports
    tools/clav.py effects FILE    Superstition Clav's chain alone, as ready effects (to try it on a recording)

The strings are Dussek's, on its clavinet (source-builds/dussek-instruments: its
clavichord with one string a key, heard by a pickup), dry. The rest is what a
preamp and a pedal do, with Calf's effects (LV2, in this pack):

    Equalizer 8 Band   the pickup's switches: the lows, a nasal peak, the top
    Compressor         the keys evened out              (Superstition Clav)
    Saturator          the preamp's colour              (Superstition Clav)
    Limiter            the preamp driven: the attacks flattened, the notes' bodies brought up
    Filter             a wah (a band-pass that a knob or a pedal sweeps), off until switched on

An LV2 plugin's state in a StageRig sound is a Turtle preset in JUCE's base64:
written here from Calf's port lists, so no program has to run to make it.
FIT was fitted by measurement to the Superstition Clav of Sounds 1.23, on the
clavichord (its tone and crest), but loud notes are 11 dB over soft ones: that
one had 1 to 2, for its limiter took the touch away."""
import json, os, re, sys
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
PACK = TOOLS.parent / 'build' / 'plugins' / 'StageRig Plugins'
EXPORTS = TOOLS / 'plugin-sound-exports'
NAME = 'Superstition Clav'
URI = 'http://calf.sourceforge.net/plugins/'
TABLE = '.ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+'

# The strings alone: no room, no key noises
INSTRUMENT = {'instrument': 'clavinet', 'mic_position': '0', 'room': '-40', 'release': '0', 'knock': '0', 'condition': '0', 'sympathetic': '0'}

FIT = dict(hp=190.0, lp=15000.0, ls=-4.0, f1=1700.0, g1=12.5, q1=1.1, f2=6000.0, g2=8.0, q2=0.8, f3=480.0, g3=0.0, q3=0.9,
           c1_thr=-28.0, c1_ratio=3.0, c1_make=6.0, drive=6.0, blend=10.0, sat_in=14.0, sat_out=-9.0, lim_in=16.0, lim=-5.0, lim_rel=40.0)
LEVEL = -10.8      # dB after the limiter: as loud as the other ready sounds (a level before the effects would change the bite)
WAH = (350.0, 2200.0)       # the wah's sweep, heel to toe (Hz)
WAH_Q = 4.0
WAH_GAIN = 10.0      # dB after it: a band-pass takes level away


def juce_base64(b):
    bits, out = len(b) * 8, []
    for i in range(0, bits, 6):
        v = 0
        for k in range(6):
            p = i + k
            if p < bits and b[p // 8] & (1 << (p % 8)): v |= 1 << k
        out.append(TABLE[v])
    return '%d.%s' % (len(b), ''.join(out))


def jhash(t):           # JUCE String::hashCode, how StageRig numbers an LV2 plugin
    r = 0
    for ch in t: r = (31 * r + ord(ch)) & 0xffffffff
    return '%x' % r


def ports(ttl):
    text, found = (PACK / 'lv2' / 'calf.lv2' / (ttl + '.ttl')).read_text(), {}
    for block in re.split(r'\]\s*,\s*\[|lv2:port\s*\[', text):
        if 'lv2:ControlPort' in block and 'lv2:InputPort' in block:
            g = lambda k: re.search(k + r'\s+"?([^;\n"]*)"?\s*;', block).group(1)
            found[g('lv2:symbol')] = dict(name=g('lv2:name'), default=float(g('lv2:default')), min=float(g('lv2:minimum')), max=float(g('lv2:maximum')))
    return found


def db(x): return 10 ** (x / 20)


class Fx:
    def __init__(self, ttl, name, category, **values):
        self.ttl, self.name, self.category, self.ports = ttl, name, category, ports(ttl)
        self.values = {k: p['default'] for k, p in self.ports.items()}
        for k, x in values.items():
            assert k in self.values, (ttl, k)
            assert self.ports[k]['min'] <= x <= self.ports[k]['max'], (ttl, k, x)
            self.values[k] = x

    def plugin(self):
        uid = jhash(URI + self.ttl)
        return ('<?xml version="1.0" encoding="UTF-8"?> <PLUGIN name="%s" format="LV2" category="%s" manufacturer="Calf Studio Gear" '
                'version="" file="%s" uniqueId="%s" isInstrument="0" fileTime="0" infoUpdateTime="0" numInputs="2" numOutputs="2" '
                'isShell="0" hasARAExtension="0" uid="%s"/>' % (self.name, self.category, URI + self.ttl, uid, uid))

    def state(self):
        body = ' , '.join('[\n\t\tlv2:symbol "%s" ;\n\t\tpset:value %s\n\t]' % (k, repr(float(self.values[k]))) for k in sorted(self.values))
        return juce_base64(('<%s%s/savedState>\n\ta pset:Preset ;\n\tlv2:appliesTo <%s%s> ;\n\tlv2:port %s .\n\n'
                            % (URI, self.ttl, URI, self.ttl, body)).encode())

    def at(self, symbol, x):        # where a value is on the port's range, 0..1
        p = self.ports[symbol]
        return round((x - p['min']) / (p['max'] - p['min']), 5)

    def target(self, index, symbol, lo, hi):
        return {'effect': index, 'paramId': '', 'paramName': self.ports[symbol]['name'], 'min': self.at(symbol, lo), 'max': self.at(symbol, hi)}


def chain(c=FIT):
    return [
        Fx('Equalizer8Band', 'Calf Equalizer 8 Band', 'Equaliser Plugin', hp_active=1, hp_mode=0, hp_freq=c['hp'], lp_active=1, lp_mode=0, lp_freq=c['lp'],
           ls_active=1, ls_freq=250.0, ls_level=db(c['ls']), p1_active=1, p1_freq=c['f1'], p1_level=db(c['g1']), p1_q=c['q1'],
           p2_active=1, p2_freq=c['f2'], p2_level=db(c['g2']), p2_q=c['q2'],
           p3_active=1, p3_freq=c['f3'], p3_level=db(c['g3']), p3_q=c['q3']),
        Fx('Compressor', 'Calf Compressor', 'Compressor Plugin', threshold=db(c['c1_thr']), ratio=c['c1_ratio'], attack=8.0, release=90.0, makeup=db(c['c1_make'])),
        Fx('Saturator', 'Calf Saturator', 'Distortion Plugin', drive=c['drive'], blend=c['blend'], level_in=db(c['sat_in']), level_out=db(c['sat_out']), mix=1.0),
        Fx('Limiter', 'Calf Limiter', 'Dynamics Plugin', level_in=db(c['lim_in']), limit=db(c['lim']), attack=0.1, release=c['lim_rel'], asc=0.0, auto_level=0.0, level_out=db(LEVEL)),
        Fx('Filter', 'Calf Filter', 'Filter Plugin', mode=7.0, freq=(WAH[0] * WAH[1]) ** 0.5, res=WAH_Q, inertia=20.0, level_out=db(WAH_GAIN)),
    ]


def effects(fx, wah=False):
    return [{'plugin': f.plugin(), 'state': f.state(), 'bypassed': f.ttl == 'Filter' and not wah} for f in fx]


def knob(name, value, targets, switch=False):
    k = {'name': name, 'value': round(value, 4), 'slot': -1, 'targets': targets}
    if switch: k['switch'] = True
    return k


def mid(lo, hi, v): return (v - lo) / (hi - lo)


def wah_and_room(fx, room=None):
    """The knobs both have. `room`: the reverb's place in the chain (after these effects), or None for the chain alone."""
    at = len(fx) - 1
    knobs = [knob('Wah', 0.5, [fx[at].target(at, 'freq', *WAH)]),
             knob('Wah on', 0.0, [{'effect': at, 'paramId': '#on', 'paramName': 'on / off', 'min': 0.0, 'max': 1.0}], switch=True)]
    if room is not None:
        knobs += [knob('Room', 0.25, [{'effect': room, 'paramId': 'sym:late_level', 'paramName': 'Late Level', 'min': 0.0, 'max': 0.5},
                                      {'effect': room, 'paramId': 'sym:early_level', 'paramName': 'Early Level', 'min': 0.0, 'max': 0.25}]),
                  knob('Room on', 0.0, [{'effect': room, 'paramId': '#on', 'paramName': 'on / off', 'min': 0.0, 'max': 1.0}], switch=True)]
    return knobs


def panel(fx, c=FIT, room=None):
    eq, lim = fx[0], fx[3]
    bite = (db(c['lim_in'] - 6.0), db(c['lim_in'] + 12.0))      # the preamp from clean to hotter still
    nasal = (db(c['g1'] - 9.0), db(c['g1'] + 5.0))
    top = (1500.0, 16000.0)
    return [knob('Bite', mid(*bite, db(c['lim_in'])), [lim.target(3, 'level_in', *bite)]),
            knob('Honk', mid(*nasal, db(c['g1'])), [eq.target(0, 'p1_level', *nasal)]),
            knob('Brightness', mid(*top, c['lp']), [eq.target(0, 'lp_freq', *top)])] + wah_and_room(fx, room)


def plain():
    """Modelled Clavinet's chain and knobs: nothing but the wah touches the sound until a knob is turned."""
    eq = Fx('Equalizer8Band', 'Calf Equalizer 8 Band', 'Equaliser Plugin', hp_active=1, hp_mode=0, hp_freq=35.0, lp_active=1, lp_mode=0, lp_freq=9500.0,
            p1_active=1, p1_freq=1700.0, p1_level=1.0, p1_q=1.1, ls_active=1, ls_freq=200.0, ls_level=1.0)
    lim = Fx('Limiter', 'Calf Limiter', 'Dynamics Plugin', level_in=1.0, limit=db(-0.6), attack=0.1, release=20.0, asc=0.0, auto_level=0.0, level_out=1.0)
    wah = Fx('Filter', 'Calf Filter', 'Filter Plugin', mode=7.0, freq=(WAH[0] * WAH[1]) ** 0.5, res=WAH_Q, inertia=20.0, level_out=db(14.0))
    fx = [eq, lim, wah]
    knobs = [knob('Bite', 0.0, [lim.target(1, 'level_in', db(0), db(24)), lim.target(1, 'level_out', db(0), db(-12))]),
             knob('Honk', 0.5, [eq.target(0, 'p1_level', db(-9), db(9))]),
             knob('Bass', 0.5, [eq.target(0, 'ls_level', db(-9), db(9))]),
             knob('Brightness', mid(1500.0, 16000.0, 9500.0), [eq.target(0, 'lp_freq', 1500.0, 16000.0)])]
    return fx, knobs + wah_and_room(fx, len(fx))


def main():
    fx = chain()
    if sys.argv[1:2] == ['effects']:
        json.dump({'stagerigEffects': 1, 'name': NAME, 'kind': 'Guitar', 'about': '', 'effects': effects(fx, wah='wah' in sys.argv),
                   'mappings': [], 'panel': panel(fx)}, open(sys.argv[2], 'w'), indent=1)
        return
    sys.path.insert(0, str(TOOLS))
    import importlib
    ps, off = importlib.import_module('plugin-sounds'), importlib.import_module('offline-sounds')
    e = json.load(open(EXPORTS / 'Modelled Clavichord.json'))
    slot = e['slot']
    state = ps.b64_decode(slot['state'])
    slot['state'] = ps.b64_encode(off.with_component(state, off.set_keys(off.component(state), INSTRUMENT)))
    chained = chain()
    for name, (fx, knobs) in {NAME: (chained, panel(chained, room=len(chained))), 'Modelled Clavinet': plain()}.items():
        (EXPORTS / (name + '.json')).write_text(json.dumps({'slot': dict(slot, soundName='Clavinet'), 'stableId': e['stableId'], 'soundName': 'Clavinet',
                                                            'effects': effects(fx), 'panel': knobs}, indent=1))
        print(EXPORTS / (name + '.json'))


if __name__ == '__main__':
    main()
