#!/usr/bin/env python3
"""Superstition Clav: Dussek's modelled clavichord made into a funk clavinet.

    tools/clav.py                 writes tools/plugin-sound-exports/Superstition Clav.json
    tools/clav.py effects FILE    its chain alone, as ready effects (to try it on a recording)

A clavinet is a clavichord with pickups, so the strings and the tangents are
Dussek's clavichord, heard close and dry, and the rest is what a pickup, a
preamp and a pedal do, with Calf's effects (LV2, in this pack):

    Equalizer 8 Band   the pickup: no lows, a nasal peak, the top rolled off
    Compressor         the keys evened out
    Saturator          the preamp's colour
    Limiter            the preamp driven hot: the attacks flattened, the notes' bodies brought up
    Filter             a wah (a band-pass that a knob or a pedal sweeps), off until switched on

An LV2 plugin's state in a StageRig sound is a Turtle preset in JUCE's base64:
written here from Calf's port lists, so no program has to run to make it.
The numbers in FIT were fitted by measurement to a reference render of the
same phrase (the band levels from 60 Hz to 12 kHz, the crest and the spread
of loud to quiet notes)."""
import json, os, re, sys
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
PACK = TOOLS.parent / 'build' / 'plugins' / 'StageRig Plugins'
EXPORTS = TOOLS / 'plugin-sound-exports'
NAME = 'Superstition Clav'
URI = 'http://calf.sourceforge.net/plugins/'
TABLE = '.ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+'

# The clavichord as a pickup hears it: the recording's microphones, no room
INSTRUMENT = {'mic_position': '0', 'room': '-40'}

FIT = dict(hp=140.0, lp=9500.0, ls=-3.0, f1=1700.0, g1=9.0, q1=1.1, f2=3400.0, g2=3.0, q2=1.4, f3=480.0, g3=4.5, q3=0.9,
           c1_thr=-24.0, c1_make=6.0, drive=8.0, blend=10.0, sat_in=12.0, sat_out=-6.0, lim_in=18.0, lim=-6.0, lim_rel=20.0)
LEVEL = -10.9      # dB after the limiter: as loud as the other ready sounds (-23 LUFS on the probe's notes)
WAH = (350.0, 2200.0)       # the wah's sweep, heel to toe (Hz)
WAH_Q = 4.0
WAH_GAIN = 6.0      # dB after it: a band-pass takes level away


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
        Fx('Compressor', 'Calf Compressor', 'Compressor Plugin', threshold=db(c['c1_thr']), ratio=4.0, attack=3.0, release=90.0, makeup=db(c['c1_make'])),
        Fx('Saturator', 'Calf Saturator', 'Distortion Plugin', drive=c['drive'], blend=c['blend'], level_in=db(c['sat_in']), level_out=db(c['sat_out']), mix=1.0),
        Fx('Limiter', 'Calf Limiter', 'Dynamics Plugin', level_in=db(c['lim_in']), limit=db(c['lim']), attack=0.1, release=c['lim_rel'], asc=0.0, auto_level=0.0, level_out=db(LEVEL)),
        Fx('Filter', 'Calf Filter', 'Filter Plugin', mode=7.0, freq=(WAH[0] * WAH[1]) ** 0.5, res=WAH_Q, inertia=20.0, level_out=db(WAH_GAIN)),
    ]


def effects(fx, wah=False):
    return [{'plugin': f.plugin(), 'state': f.state(), 'bypassed': f.ttl == 'Filter' and not wah} for f in fx]


def panel(fx, c=FIT, room=None):
    """Its knobs. `room`: the reverb's place in the chain (after these effects), or None for the chain alone."""
    eq, lim, wah = fx[0], fx[3], fx[4]
    def knob(name, value, targets, switch=False):
        k = {'name': name, 'value': round(value, 4), 'slot': -1, 'targets': targets}
        if switch: k['switch'] = True
        return k
    def mid(lo, hi, v): return (v - lo) / (hi - lo)
    bite = (c['lim_in'] - 14.0, c['lim_in'] + 8.0)      # the preamp from clean to hotter still
    nasal = (c['g1'] - 9.0, c['g1'] + 4.0)
    top = (max(1500.0, c['lp'] * 0.4), min(16000.0, c['lp'] * 2.0))
    knobs = [knob('Bite', mid(*bite, c['lim_in']), [lim.target(3, 'level_in', db(bite[0]), db(bite[1]))]),
             knob('Honk', mid(*nasal, c['g1']), [eq.target(0, 'p1_level', db(nasal[0]), db(nasal[1]))]),
             knob('Brightness', mid(*top, c['lp']), [eq.target(0, 'lp_freq', *top)]),
             knob('Wah', 0.5, [wah.target(4, 'freq', *WAH)]),
             knob('Wah on', 0.0, [{'effect': 4, 'paramId': '#on', 'paramName': 'on / off', 'min': 0.0, 'max': 1.0}], switch=True)]
    if room is not None:
        knobs += [knob('Room', 0.25, [{'effect': room, 'paramId': 'sym:late_level', 'paramName': 'Late Level', 'min': 0.0, 'max': 0.5},
                                      {'effect': room, 'paramId': 'sym:early_level', 'paramName': 'Early Level', 'min': 0.0, 'max': 0.25}]),
                  knob('Room on', 0.0, [{'effect': room, 'paramId': '#on', 'paramName': 'on / off', 'min': 0.0, 'max': 1.0}], switch=True)]
    return knobs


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
    (EXPORTS / (NAME + '.json')).write_text(json.dumps({'slot': slot, 'stableId': e['stableId'], 'soundName': 'Clavichord',
                                                        'effects': effects(fx), 'panel': panel(fx, room=len(fx))}, indent=1))
    print(EXPORTS / (NAME + '.json'))


if __name__ == '__main__':
    main()
