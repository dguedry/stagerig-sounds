"""The Percussion Kit: VCSL's hand percussion, each sound moved to its General MIDI
percussion key (54 tambourine .. 84 bar chimes), so drum pads and drum patterns
play it, and it sits beside a drum kit (which keeps 35-53) without overlapping.

kit_sfz(vcsl) writes the program's text: each instrument's own <group> settings
and regions, copied unchanged but for the key and the folder in front of the
sample, so the recordings, velocity layers and round robins are VCSL's own."""
import os, re

S, M, A = 'Idiophones/Struck Idiophones/', 'Membranophones/Struck Membranophones/', 'Aerophones/Edge-blown Aerophones/'

# General MIDI key: (VCSL program, the key that sound is on there, what it is)
KIT = {
    39: (S + 'Claps.sfz', 60, 'hand clap'),
    54: (S + 'Tambourine 1.sfz', 60, 'tambourine'),
    56: (S + 'Cowbells.sfz', 62, 'cowbell'),
    58: (S + 'Vibraslap.sfz', 60, 'vibraslap'),
    60: (M + 'Bongos.sfz', 60, 'high bongo'),
    61: (M + 'Bongos.sfz', 63, 'low bongo'),
    62: (M + 'Conga.sfz', 62, 'muted high conga'),
    63: (M + 'Conga.sfz', 63, 'open high conga'),
    64: (M + 'Conga.sfz', 65, 'low conga'),
    67: (S + 'Agogo Bells.sfz', 60, 'high agogo'),
    68: (S + 'Agogo Bells.sfz', 61, 'low agogo'),
    69: (S + 'Cabasa.sfz', 60, 'cabasa'),
    70: (S + 'Shaker, Small.sfz', 61, 'maracas'),
    71: (A + 'Ball Whistle.sfz', 61, 'short whistle'),
    72: (A + 'Ball Whistle.sfz', 60, 'long whistle'),
    73: (S + 'Guiro.sfz', 61, 'short guiro'),
    74: (S + 'Guiro.sfz', 62, 'long guiro'),
    75: (S + 'Claves.sfz', 60, 'claves'),
    76: (S + 'Woodblock.sfz', 60, 'high wood block'),
    77: (S + 'Woodblock.sfz', 61, 'low wood block'),
    80: (S + 'Triangles.sfz', 62, 'muted triangle'),
    81: (S + 'Triangles.sfz', 60, 'open triangle'),
    82: (S + 'Shaker, Large.sfz', 60, 'shaker'),
    83: (S + 'Sleigh Bells.sfz', 60, 'jingle bells'),
    84: (S + 'Mark Trees.sfz', 60, 'bar chimes'),
}

KEYS = re.compile(r'\b(lokey|hikey|key|pitch_keycenter)=(\d+)')

def _parse(text):
    """[(group opcodes text, [region text...])] of one VCSL program."""
    text = re.sub(r'//[^\n]*', '', text)
    out, group = [], None
    for part in re.split(r'(?=<(?:group|region|control|global|master)>)', text):
        if part.startswith('<group>'): group = (part[len('<group>'):], []); out.append(group)
        elif part.startswith('<region>'):
            if group is None: group = ('', []); out.append(group)
            group[1].append(part[len('<region>'):])
        elif part.strip().startswith('<'): raise SystemExit('percussion: unexpected header in ' + part[:40])
    return out

def _on_key(region, key):
    m = re.search(r'\blokey=(\d+)', region) or re.search(r'\bkey=(\d+)', region)
    return m and int(m.group(1)) == key

def kit_sfz(vcsl):
    vcsl = os.path.expanduser(vcsl)
    lines = ['// StageRig Percussion Kit: VCSL (CC0) hand percussion on the General MIDI percussion keys.',
             '// Made by tools/percussion.py; each <group> is the VCSL program named above it, unchanged',
             '// but for the key and the sample folder.', '']
    for gm, (prog, key, what) in sorted(KIT.items()):
        folder = os.path.dirname(prog)
        groups = _parse(open(os.path.join(vcsl, prog), encoding='latin-1').read())
        n = 0
        for opcodes, regions in groups:
            mine = [r for r in regions if _on_key(r, key)]
            if not mine: continue
            lines += ['// %d %s: %s key %d' % (gm, what, os.path.basename(prog), key), '<group>' + opcodes.rstrip()]
            for r in mine:
                r = KEYS.sub(lambda m: '%s=%d' % (m.group(1), gm), r)
                r = re.sub(r'\bsample=([^\n]+)', lambda m: 'sample=%s/%s' % (folder, m.group(1).strip()), r)
                lines.append('<region>' + r.rstrip()); n += 1
        if not n: raise SystemExit('percussion: nothing on key %d in %s' % (key, prog))
    return '\n'.join(lines) + '\n'

if __name__ == '__main__':
    import sys
    sys.stdout.write(kit_sfz(sys.argv[1] if len(sys.argv) > 1 else '~/Downloads/VCSL-1.2.2-RC'))
