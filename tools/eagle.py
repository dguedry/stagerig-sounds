#!/usr/bin/env python3
"""Fly Like an Eagle Organ: a warm Hammond through a slow Leslie with a little grit and a tape
echo, for the chords under "time keeps on slippin'".

    tools/eagle.py                writes its export into tools/plugin-sound-exports

The organ is setBfree's, from the Hammond B3 export, with its state set here (setBfree keeps
it as the controller values its settings answer to, 0..127: "M upper.drawbar8=0"):

    drawbars 88 8800 000     the four low ones full: a warm foundation, no scream on top
    percussion on the third harmonic, fast: a light click on the stabs
    chorus C3 on
    Leslie slow (chorale); the sustain pedal changes it to fast (tremolo) and back, for the
    chorus (setBfree's own doing, as is the mod wheel: down slow, middle stopped, up fast)
    its overdrive on, with the swell pedal at 70 of 100 so it is pushed only a little: grit, not distortion
    an expression pedal (controller 11) is that swell pedal: all the way down is louder and grittier

Then Calf's effects (LV2, in this pack), written as in clav.py:

    Equalizer 5 Band   Bass and Brightness. setBfree's Leslie gives what is above 400 Hz some 10 dB under what is
                       below it (measured, one drawbar at a time), so the horn has little to turn: the shelf
                       gives some of it back
    Vintage Delay      the tape echo: dotted eighths at 92 to the minute, each repeat duller

and the hall after them. setBfree has no parameters a knob can turn, so the drawbars and
the Leslie are changed in its own window. The settings follow a description
of the record's organ, not a measurement of it."""
import json, re
from pathlib import Path
import importlib
import clav
from clav import Fx, db, knob, mid

ps = importlib.import_module('plugin-sounds')
EXPORTS = Path(__file__).resolve().parent / 'plugin-sound-exports'
NAME = 'Fly Like an Eagle Organ'

DRAWBARS = '888800000'
SWELL = 89                          # of 127, the swell pedal as the sound opens: 3 dB less into the overdrive
BARS = ['16', '513', '8', '4', '223', '2', '135', '113', '1']
ORGAN = dict({'upper.drawbar' + b: round(127 - int(d) * 127 / 8) for b, d in zip(BARS, DRAWBARS)}, **{
    'percussion.enable': 127,
    'percussion.harmonic': 0,       # third
    'percussion.volume': 0,         # normal: soft is 30 dB under the note through this Leslie, not heard
    'percussion.decay': 127,        # fast
    'vibrato.knob': 127,            # C3
    'vibrato.routing': 64,          # on the upper manual, the one the keys play
    'vibrato.upper': 127,
    'rotary.speed-preset': 0,       # slow
    'rotary.speed-select': 60,      # horn and drum both
    'overdrive.enable': 127,
    'swellpedal1': SWELL,           # before the overdrive: how hard it is driven (setting its input gain makes
    'swellpedal2': SWELL,           # setBfree print a line each time)
    'reverb.mix': 0,                # the hall does it
})

BPM, STEPS = 92.0, 3                # the echo: three sixteenths at the song's tempo, 489 ms
ECHO = (0.0, 1.0)                   # how loud the repeats, the knob's ends
ECHO_AT = 0.4
REPEATS = (0.0, 0.7)
REPEATS_AT = 0.45
TONE = (0.0, 16.0)                  # dB, Brightness: a shelf from 500 Hz
TONE_AT = 9.0
BASS = (-9.0, 6.0)


def organ(state):
    text = state.decode()
    for k, v in ORGAN.items():
        text, n = re.subn(r'\bM %s=\d+$' % re.escape(k), 'M %s=%d' % (k, v), text, flags=re.M)
        assert n == 1, k
    return text.encode()


def chain():
    return [
        Fx('Equalizer5Band', 'Calf Equalizer 5 Band', 'Equaliser Plugin', ls_active=1, ls_freq=180.0, ls_level=1.0, hs_active=1, hs_freq=500.0, hs_level=db(TONE_AT)),
        Fx('VintageDelay', 'Calf Vintage Delay', 'Delay Plugin', timing=0.0, bpm=BPM, subdiv=4.0, time_l=float(STEPS), time_r=float(STEPS),
           feedback=REPEATS_AT, amount=ECHO_AT, dry=1.0, mix_mode=0.0, medium=1.0, width=1.0),
    ]


def panel(fx, room):
    eq, echo = fx
    return [knob('Echo', mid(*ECHO, ECHO_AT), [echo.target(1, 'amount', *ECHO)]),
            knob('Echo on', 1.0, [{'effect': 1, 'paramId': '#on', 'paramName': 'on / off', 'min': 0.0, 'max': 1.0}], switch=True),
            knob('Repeats', mid(*REPEATS, REPEATS_AT), [echo.target(1, 'feedback', *REPEATS)]),
            knob('Brightness', mid(*TONE, TONE_AT), [eq.target(0, 'hs_level', db(TONE[0]), db(TONE[1]))]),
            knob('Bass', mid(*BASS, 0.0), [eq.target(0, 'ls_level', db(BASS[0]), db(BASS[1]))]),
            knob('Room', 0.3, [{'effect': room, 'paramId': 'sym:late_level', 'paramName': 'Late Level', 'min': 0.0, 'max': 0.5},
                               {'effect': room, 'paramId': 'sym:early_level', 'paramName': 'Early Level', 'min': 0.0, 'max': 0.25}])]


def main():
    e = json.load(open(EXPORTS / 'Hammond B3.json'))
    slot = e['slot']
    slot['state'] = ps.b64_encode(organ(ps.b64_decode(slot['state'])))
    fx = chain()
    out = EXPORTS / (NAME + '.json')
    out.write_text(json.dumps({'slot': slot, 'stableId': e['stableId'], 'soundName': '', 'effects': clav.effects(fx), 'panel': panel(fx, len(fx))}, indent=1))
    print(out)


if __name__ == '__main__':
    main()
