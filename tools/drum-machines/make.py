#!/usr/bin/env python3
"""Makes the Drum Machines library: two sets of 808 drum hits from Freesound, each laid out on
the General MIDI drum keys (the keys MIDI channel 10 plays).

    make.py <folder to keep the downloads in> <the library's folder>

Freesound gives a sound's own file only to someone logged in, so this takes the site's
high-quality Ogg Vorbis preview of each, as it is. The library:

    808 Drum Kit.sfz          a Roland TR-08 (Roland's own remake of the TR-808), by Karman_Lyne
    Gritty 808 Drum Kit.sfz   "drum hits processed to sound like an 808", by Uberproduktion
    Samples/<kit>/<voice>.ogg
    Keys.txt                  which key plays what
    Sources.txt               where each recording came from and who made it

A TR-808 has sixteen voices and a drum kit has more keys than that, so the three toms are
tuned to six, the one cymbal serves as crash, ride and splash, and the high conga as bongos."""
import os, sys, urllib.request

# kit: (who, their Freesound number, what Freesound says of the pack, {voice: sound number})
KITS = {
    '808 Drum Kit': ('Karman_Lyne', 1478679, 'Roland TR08 100% gain, default tuning: mono recording from a Roland TR08 into a MPC1000', dict(
        kick=519306, snare=520171, rim=520172, clap=519305, closed=519308, open=519307, cymbal=519302, cowbell=519303,
        lowtom=520168, midtom=520174, hightom=520170, lowconga=519310, midconga=520167, highconga=519309, maracas=520173, claves=519304)),
    'Gritty 808 Drum Kit': ('Uberproduktion', 3677139, 'Filthy Drums 808 Analog Drum Hits: drum hits processed to sound like an 808', dict(
        kick=455633, snare=455642, rim=455640, clap=455632, closed=455639, open=455638, cymbal=455634, cowbell=455635,
        lowtom=455643, midtom=455644, hightom=455645, lowconga=455637, midconga=455636, highconga=455630, maracas=455641, claves=455631)),
}
NAMES = dict(kick='Bass drum', snare='Snare', rim='Rim shot', clap='Hand clap', closed='Closed hi-hat', open='Open hi-hat', cymbal='Cymbal',
             cowbell='Cowbell', lowtom='Low tom', midtom='Mid tom', hightom='High tom', lowconga='Low conga', midconga='Mid conga',
             highconga='High conga', maracas='Maracas', claves='Claves')
# Every recording peaks at full scale, which leaves the short bright ones and the round ones
# far louder beside the kick and snare than the machine has them: this many dB on each.
LEVEL = dict(kick=0, snare=0, rim=-4, clap=-3, closed=-8, open=-8, cymbal=-7, cowbell=-7, lowtom=-4, midtom=-4, hightom=-4,
             lowconga=-7, midconga=-7, highconga=-7, maracas=-10, claves=-7)
# General MIDI key: (what the key is called, voice, cents, extra opcodes)
SHORT = ' ampeg_decay=0.5 ampeg_sustain=0'
MAP = {
    35: ('Bass drum 2', 'kick', -200, ''), 36: ('Bass drum 1', 'kick', 0, ''), 37: ('Side stick', 'rim', 0, ''),
    38: ('Snare', 'snare', 0, ''), 39: ('Hand clap', 'clap', 0, ''), 40: ('Snare 2', 'snare', 200, ''),
    41: ('Low floor tom', 'lowtom', -200, ''), 43: ('High floor tom', 'lowtom', 100, ''), 45: ('Low tom', 'midtom', -100, ''),
    47: ('Low-mid tom', 'midtom', 200, ''), 48: ('High-mid tom', 'hightom', 0, ''), 50: ('High tom', 'hightom', 300, ''),
    42: ('Closed hi-hat', 'closed', 0, ' group=1'), 44: ('Pedal hi-hat', 'closed', 0, ' group=1 volume=-5'),
    46: ('Open hi-hat', 'open', 0, ' group=2 off_by=1'),
    49: ('Crash cymbal', 'cymbal', 0, ''), 57: ('Crash cymbal 2', 'cymbal', -200, ''), 52: ('Chinese cymbal', 'cymbal', -500, ''),
    51: ('Ride cymbal', 'cymbal', 300, SHORT), 59: ('Ride cymbal 2', 'cymbal', 500, SHORT), 55: ('Splash cymbal', 'cymbal', 700, SHORT),
    56: ('Cowbell', 'cowbell', 0, ''), 53: ('Ride bell', 'cowbell', 700, ''),
    60: ('High bongo', 'highconga', 500, ''), 61: ('Low bongo', 'highconga', 200, ''),
    62: ('Mute high conga', 'highconga', 0, ''), 63: ('Open high conga', 'midconga', 0, ''), 64: ('Low conga', 'lowconga', 0, ''),
    69: ('Cabasa', 'maracas', -300, ''), 70: ('Maracas', 'maracas', 0, ''), 82: ('Shaker', 'maracas', 200, ''),
    75: ('Claves', 'claves', 0, ''), 76: ('High wood block', 'claves', -500, ''), 77: ('Low wood block', 'claves', -1000, ''),
}
NOTE = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']


def main():
    dl, out = sys.argv[1], sys.argv[2]
    keys, sources = [], []
    for kit, (who, uid, about, voices) in KITS.items():
        os.makedirs(os.path.join(dl, kit), exist_ok=True)
        os.makedirs(os.path.join(out, 'Samples', kit), exist_ok=True)
        sources.append('\n%s\n  %s\n  by %s on Freesound, CC0 1.0\n' % (kit, about, who))
        for v, n in voices.items():
            got = os.path.join(dl, kit, '%d.ogg' % n)
            if not (os.path.isfile(got) and os.path.getsize(got)):
                url = 'https://cdn.freesound.org/previews/%d/%d_%d-hq.ogg' % (n // 1000, n, uid)
                with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})) as r, open(got, 'wb') as f:
                    f.write(r.read())
            with open(got, 'rb') as a, open(os.path.join(out, 'Samples', kit, NAMES[v] + '.ogg'), 'wb') as b: b.write(a.read())
            sources.append('  %-14s https://freesound.org/s/%d/\n' % (NAMES[v], n))
        s = ['// %s: 808 drum hits on the General MIDI drum keys. Made by tools/drum-machines/make.py for StageRig;' % kit,
             '// who made the recordings is in Sources.txt. A hit plays to its end whenever the key comes up, and the',
             '// closed hi-hat stops the open one.', '',
             '<control> default_path=Samples/%s/' % kit,
             '<global> loop_mode=one_shot amp_veltrack=75 ampeg_release=0.05', '']
        for k in sorted(MAP):
            what, v, cents, more = MAP[k]
            level = LEVEL[v] + (-5 if 'volume=-5' in more else 0)
            more = more.replace(' volume=-5', '')
            s.append('<region> key=%d pitch_keycenter=%d pitch_keytrack=0 sample=%s.ogg%s%s%s  // %s'
                     % (k, k, NAMES[v], ' tune=%d' % cents if cents and abs(cents) <= 100 else ' transpose=%d' % (cents // 100) if cents else '',
                        ' volume=%d' % level if level else '', more, what))
        open(os.path.join(out, kit + '.sfz'), 'w').write('\n'.join(s) + '\n')
    for k in sorted(MAP):
        what, v, cents, _ = MAP[k]
        keys.append('%3d  %-3s %-17s %s%s\n' % (k, NOTE[k % 12] + str(k // 12 - 1), what, NAMES[v],
                                                '' if not cents else ', tuned %s' % ('up' if cents > 0 else 'down')))
    open(os.path.join(out, 'Keys.txt'), 'w').write(
        'The keys of the 808 drum kits: the General MIDI drum keys, as MIDI channel 10 plays them.\n'
        'An 808 has sixteen voices, so some keys share one, tuned up or down.\n\n'
        'Key  Note General MIDI     808 voice\n' + ''.join(keys))
    open(os.path.join(out, 'Sources.txt'), 'w').write(
        'Drum Machines, put together for StageRig by tools/drum-machines/make.py.\n'
        'Every recording is from Freesound (freesound.org) under CC0 1.0, the public domain dedication,\n'
        'and is here as Freesound\'s high-quality Ogg Vorbis preview of it, unchanged.\n' + ''.join(sources))


if __name__ == '__main__':
    main()
