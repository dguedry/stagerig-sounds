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
sound (a program of its own, a Surge .fxp, a DX7 cartridge's voice, or its default;
OB-Xf's and Odin 2's patch files are put into an export of the plugin as it starts) and writes the slot
(see StageRig's Tests/EngineTest.cpp). The ones marked OWN| are not exported:
tools/offline-sounds.py writes them without StageRig. Run it with LV2_PATH set to the pack's
lv2 folder. Levels are kept in levels.json with the sampled sounds', and found
the same way (levels.py).
"""
import json, os, re, struct, sys
from xml.sax.saxutils import quoteattr
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sounds import REVERBS
import levels as lv

TOP = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PACK = os.path.join(TOP, 'build', 'plugins', 'StageRig Plugins')
EXT = '.stagerig-sound'
SURGE = PACK + '/SurgeXTData/patches_factory/'
ZYN = 'LV2|http://zynaddsubfx.sourceforge.net'
SM = 'LV2|http://jpcima.sdf1.org/lv2/string-machine-mk2|'
SURGE_VST3 = 'VST3|' + PACK + '/vst3/Surge XT.vst3'
DEXED = 'VST3|' + PACK + '/vst3/Dexed.vst3|' + PACK + '/DX7 cartridges/Yamaha DX7 factory/'


OBXF_PATCHES = PACK + '/Plugin data/Surge Synth Team/OB-Xf/Patches/'
OBXF_INIT = 'OB-Xf Init'      # an export of OB-Xf as it starts: the patches are put into its state


def obxf(name, kind, about, patch, rev):
    """One of OB-Xf's own factory patches (CC0), played by OB-Xf."""
    return (name, kind, about + ', on OB-Xf', 'OBXF|' + patch, rev)


# JUCE's MemoryBlock base64 (MemoryBlock::toBase64Encoding), as StageRig keeps a plugin's state
B64 = ".ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+"

def b64_decode(s):
    n, _, body = s.partition('.')
    out, pos = bytearray(int(n)), 0
    for c in body:
        v = B64.index(c)
        for i in range(6):
            if v >> i & 1 and (pos + i) // 8 < len(out): out[(pos + i) // 8] |= 1 << ((pos + i) % 8)
        pos += 6
    return bytes(out)

def b64_encode(b):
    bits, out = len(b) * 8, []
    for pos in range(0, bits, 6):
        out.append(B64[sum(1 << i for i in range(6) if pos + i < bits and b[(pos + i) // 8] >> ((pos + i) % 8) & 1)])
    return '%d.%s' % (len(b), ''.join(out))

def xml_chunk(data):
    """JUCE's binary XML (AudioProcessor::copyXmlToBinary): its text, and what follows it."""
    assert data[:4] == b'VC2!', 'not JUCE binary XML'
    n = int.from_bytes(data[4:8], 'little')
    return data[8:8 + n].decode('utf-8'), data[9 + n:]

def to_chunk(text, rest=b''):
    t = text.encode('utf-8')
    return b'VC2!' + len(t).to_bytes(4, 'little') + t + b'\0' + rest


def obxf_export(exports, patch):
    """The export of OB-Xf as it starts, with one of its patch files in its state: OB-Xf
    keeps its sound as <OB-Xf single-program-format="1"><program .../>, and a patch
    file (.fxp) holds the same attributes on its <OB-Xf> element."""
    e = json.load(open(out_file(exports, OBXF_INIT)))
    data = open(OBXF_PATCHES + patch, 'rb').read()
    i = data.index(b'VC2!')
    ptext, _ = xml_chunk(data[i:])
    attrs = re.search(r'<OB-Xf ([^>]*?)/?>', ptext).group(1)
    attrs = re.sub(r'\s*ob-xf_version="[^"]*"', '', attrs).strip()
    outer, orest = xml_chunk(b64_decode(e['slot']['state']))
    inner, irest = xml_chunk(b64_decode(re.search(r'<IComponent>([^<]*)</IComponent>', outer).group(1)))
    inner2, n = re.subn(r'<program [^>]*/>', lambda m: '<program ' + attrs + '/>', inner)
    assert n == 1, 'OB-Xf state without one <program>'
    outer2 = re.sub(r'<IComponent>[^<]*</IComponent>', lambda m: '<IComponent>' + b64_encode(to_chunk(inner2, irest)) + '</IComponent>', outer)
    e = json.loads(json.dumps(e))
    e['slot']['state'] = b64_encode(to_chunk(outer2, orest))
    e['slot']['soundName'] = e['soundName'] = re.search(r'programName="([^"]*)"', attrs).group(1)
    return e


ODIN_PRESETS = PACK + '/Plugin data/odin2/Factory Presets/'
ODIN_INIT = 'Odin2 Init'      # an export of Odin 2 as it starts: the presets are put into its state


def odin(name, kind, about, preset, rev=None):
    """One of Odin 2's own factory presets (GPL-3.0, with Odin), played by Odin 2."""
    return (name, kind, about + ', on Odin 2', 'ODIN|' + preset, rev)


def odin_tree(b, i=0):
    """A JUCE ValueTree as ValueTree::writeToStream writes it (an Odin 2 .odin preset):
    returns (type, [(name, value text)], [children]) and where it ends."""
    def cint(i):
        n = b[i] & 0x7f
        v = int.from_bytes(b[i + 1:i + 1 + n], 'little')
        return (-v if b[i] & 0x80 else v), i + 1 + n
    def cstr(i):
        j = b.index(0, i)
        return b[i:j].decode('utf-8'), j + 1
    kind, i = cstr(i)
    n, i = cint(i)
    props = []
    for _ in range(n):
        k, i = cstr(i)
        size, i = cint(i)
        t, d = b[i], b[i + 1:i + size]
        i += size
        if t == 1: v = str(int.from_bytes(d, 'little', signed=True))
        elif t == 2: v = '1'
        elif t == 3: v = '0'
        elif t == 4: v = repr(struct.unpack('<d', d)[0])
        elif t == 5: v = d.rstrip(b'\0').decode('utf-8')
        elif t == 6: v = str(int.from_bytes(d, 'little', signed=True))
        else: raise ValueError('ValueTree value type %d' % t)
        props.append((k, v))
    n, i = cint(i)
    kids = []
    for _ in range(n):
        c, i = odin_tree(b, i)
        kids.append(c)
    return (kind, props, kids), i


def odin_xml(t):
    kind, props, kids = t
    a = ''.join(' %s=%s' % (k, quoteattr(v)) for k, v in props)
    return '<%s%s/>' % (kind, a) if not kids else '<%s%s>%s</%s>' % (kind, a, ''.join(map(odin_xml, kids)), kind)


def odin_export(exports, preset):
    """The export of Odin 2 as it starts, with one of its presets as its state: Odin keeps
    its sound as the XML of the same ValueTree a .odin file holds (its setStateInformation
    and its preset browser both hand it to readPatch), plus its tuning and MIDI learn."""
    e = json.load(open(out_file(exports, ODIN_INIT)))
    tree, end = odin_tree(open(ODIN_PRESETS + preset, 'rb').read())
    assert tree[0] == 'Odin', preset
    outer, orest = xml_chunk(b64_decode(e['slot']['state']))
    inner, irest = xml_chunk(b64_decode(re.search(r'<IComponent>([^<]*)</IComponent>', outer).group(1)))
    keep = ''.join(re.findall(r'<(?:midi_learn|tuning_scl|tuning_kbm)\b[^>]*/>', inner))
    assert keep.count('<tuning_') == 2, 'Odin 2 state without its tuning'
    inner2 = '<?xml version="1.0" encoding="UTF-8"?> ' + odin_xml(tree)[:-len('</Odin>')] + keep + '</Odin>'
    outer2 = re.sub(r'<IComponent>[^<]*</IComponent>', lambda m: '<IComponent>' + b64_encode(to_chunk(inner2, irest)) + '</IComponent>', outer)
    e = json.loads(json.dumps(e))
    e['slot']['state'] = b64_encode(to_chunk(outer2, orest))
    e['slot']['soundName'] = e['soundName'] = os.path.basename(preset)[:-len('.odin')]
    return e


def own(name, kind, about, rev=None):
    """A sound whose export tools/offline-sounds.py writes, without StageRig."""
    return (name, kind, about, 'OWN|', rev)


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
    # The same organ, warm and a little gritty, on a slow Leslie with a tape echo (tools/eagle.py)
    own('Fly Like an Eagle Organ', 'Organs', 'A warm Hammond with a little grit on a slow Leslie, and a tape echo, for the chords under "time keeps on '
        'slippin\'": the sustain pedal speeds the Leslie up and slows it again, an expression pedal swells it; knobs for the echo, its repeats, '
        'brightness, bass and room, on setBfree', 'hall'),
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
    # OB-Xf's own factory patches (CC0): the Oberheim OB-X's brass, strings and pads
    obxf('OB-X Brass', 'Brass', 'The bright OB-X brass of eighties rock', 'Brass/Obright Original.fxp', 'room'),
    obxf('OB-X Brass Section', 'Brass', 'Synth brass in big chords', 'Brass/Brass Section Chords.fxp', 'room'),
    obxf('OB-X Strings', 'Strings', 'A large synth string section', 'Strings/String Section Large.fxp', 'hall'),
    obxf('OB-X Soft Strings', 'Strings', 'Soft synth strings, for under a singer', 'Strings/Soft Strings.fxp', 'hall'),
    obxf('OB-X Pad', 'Synths', 'The classic OB pad', 'Pads/OB One.fxp', 'hall'),
    obxf('OB-X Warm Pad', 'Synths', 'A warm, slow pad', 'Pads/Warmth.fxp', 'hall'),
    obxf('OB-X Keys', 'Pianos & Keys', 'Polysynth keys, the OB-X way', "Keys/It's an OB-X!.fxp", 'room'),
    obxf('OB-X Electric Piano', 'Pianos & Keys', 'A synth electric piano, after the Roland JX', 'Keys/JX E. Piano 1.fxp', 'room'),
    obxf('OB-X Bass', 'Bass', 'A fat OB-X synth bass', 'Basses/OBX Bass 1.fxp', None),
    obxf('OB-X Lead', 'Synths', 'A unison rock lead', 'Leads/Rock Unison.fxp', None),
    # Odin 2's own factory presets: a modern analog-style synth's keys, pads, basses and leads
    odin('Odin Electric Piano', 'Pianos & Keys', 'A synth electric piano', 'Keys/Electric Piano [tx].odin'),
    odin('Odin Mellow Keys', 'Pianos & Keys', 'Soft, mellow synth keys', 'Keys/Mellow Keys [tx].odin'),
    odin('Odin Pianet', 'Pianos & Keys', 'A Pianet-style reed piano', 'Keys/Pianet.odin'),
    odin('Odin Warm Pad', 'Synths', 'A warm pad', 'Pads/Warm-Pad [Photonic].odin'),
    odin('Odin Synthwave Pad', 'Synths', 'A wide eighties synthwave pad', 'Pads/Synthwave Pad.odin'),
    odin('Odin Strings', 'Strings', 'Synth strings that swell with the mod wheel', 'Pads/Strings (MW,AT) [Photonic].odin'),
    odin('Odin Choir', 'Voices', 'A synth choir singing "aah"', 'Pads/Choir Aahs 1 [RS].odin'),
    odin('Odin Brass', 'Brass', 'Synth brass', 'Leads/Synth Brass.odin'),
    odin('Odin Church Organ', 'Organs', 'A pipe organ', 'Organ/Church Organ.odin'),
    odin('Odin Analog Bass', 'Bass', 'An analog synth bass', 'Bass/Analog Bass [tx].odin'),
    odin('Odin Deep Bass', 'Bass', 'A deep, round synth bass', 'Bass/DeepBass [Photonic].odin'),
    odin('Odin Lead', 'Synths', 'A singing synth lead with vibrato', 'Leads/Vibrato Lead.odin'),
    odin('Odin Pluck', 'Synths', 'A short synth pluck', 'Stabs/Pluck.odin'),
    odin('Odin Bells', 'Mallets & Bells', 'Airy synth bells', 'Chimes/Ethereal Bells.odin'),
    # The Juno-106's own factory patches, on Ultramaster KR-106
    own('Juno Strings', 'Strings', 'The Juno strings, chorus and all, on Ultramaster KR-106'),
    own('Juno Moving Strings', 'Strings', 'Juno strings that shimmer slowly, on Ultramaster KR-106'),
    own('Juno Pad', 'Synths', 'The warm Juno pad, on Ultramaster KR-106'),
    own('Juno Choir', 'Voices', 'A soft Juno choir, on Ultramaster KR-106'),
    own('Juno Brass', 'Brass', 'Juno-106 synth brass, on Ultramaster KR-106'),
    own('Juno Electric Piano', 'Pianos & Keys', 'The Juno electric piano, on Ultramaster KR-106'),
    own('Juno Clavinet', 'Pianos & Keys', 'The Juno clavinet, on Ultramaster KR-106'),
    own('Juno Organ', 'Organs', 'The Juno organ, on Ultramaster KR-106'),
    own('Juno Bass', 'Bass', 'The round Juno synth bass, on Ultramaster KR-106'),
    own('Juno Lead', 'Synths', 'A Juno lead, on Ultramaster KR-106'),
    # Dussek's modelled instruments. The first is StageRig's own piano: Dussek's Grand K (made from
    # its Grand A in tools/source-builds/dussek.sh), voiced in offline-sounds.py, with a panel of knobs
    own('StageRig Piano', 'Pianos & Keys', 'A warm, full concert grand with no samples in it, so it loads in about a second: the same hammer and '
        'touch on every key, with knobs for brightness, hammer thump, bass, warmth, width, resonance, harmonics, room and more, on Dussek', 'room'),
    own('StageRig Grand', 'Pianos & Keys', 'StageRig Piano with harder hammers: a brighter concert grand that rings out, with no samples in it; '
        'the same knobs, on Dussek', 'room'),
    own('StageRig Grand 2', 'Pianos & Keys', 'A concert grand with every key matched to its neighbours: one hammer and one tone from '
        'bottom to top, full in the bass and singing on top, with no samples in it; the same knobs as StageRig Grand, on Dussek', 'room'),
    own('Modelled Grand Piano', 'Pianos & Keys', 'A grand piano with no samples in it: it loads in about a second, on Dussek', 'room'),
    own('Modelled Upright Piano', 'Pianos & Keys', 'An upright piano with no samples in it, on Dussek', 'room'),
    # Grand M, fitted key by key (tools/sound-export.py wrote it from the sound as fitted; its room is its own)
    own('StageRig Grand 3', 'Pianos & Keys', 'A concert grand fitted key by key: every string with its own overtones and decay, a strike that '
        'changes with touch, notes that sing on and a body that rings under every hammer blow, with no samples in it; Light touch sets how hard '
        'you have to play, then the same knobs as StageRig Grand, on Dussek'),
    own('Modelled Harpsichord', 'Pianos & Keys', 'A Flemish harpsichord, on Dussek', 'room'),
    own('Modelled Clavichord', 'Pianos & Keys', 'A clavichord of about 1740: quiet, and it answers to touch, on Dussek', 'room'),
    # Dussek's clavichord made into a clavinet (source-builds/dussek-instruments), and it through a hot preamp (tools/clav.py)
    own('Modelled Clavinet', 'Pianos & Keys', 'A clavinet that answers to touch: one string a key heard by a pickup, warm when played softly '
        'and biting when dug into, with knobs for bite, honk, bass, brightness and a wah, on Dussek', 'room'),
    own('Superstition Clav', 'Pianos & Keys', 'A funk clavinet with bite that answers to touch: one string a key heard by a pickup, a hot preamp '
        'and a wah to switch on, with knobs for bite, honk and brightness, on Dussek', 'room'),
    # the StageRig Clavinet: that clavinet fitted key by key, and seven sounds of it through effects (tools/sound-export.py)
    own('StageRig Clavinet', 'Pianos & Keys', 'A clavinet modelled key by key: every string with its own overtones, touch, key thump and release, '
        'dry and direct like the instrument\'s own output, with knobs for bite, honk, bass, brightness and a wah, on Dussek'),
    own('StageRig Clavinet - Superstition', 'Pianos & Keys', 'The funk clavinet of the seventies: bright, nasal and squeezed, every note with a bite '
        'at its start, on the clavinet modelled key by key; a wah waits on a switch'),
    own('StageRig Clavinet - Wah', 'Pianos & Keys', 'The StageRig Clavinet through a wah pedal: give the Wah knob to an expression pedal and rock it with the rhythm'),
    own('StageRig Clavinet - Auto-Wah', 'Pianos & Keys', 'The StageRig Clavinet through an envelope filter: the harder the key, the wider it opens, quacking on every note'),
    own('StageRig Clavinet - Overdrive', 'Pianos & Keys', 'The StageRig Clavinet into an overdriven amplifier: thick, snarling rock riffs, with a wah on a switch'),
    own('StageRig Clavinet - Phaser', 'Pianos & Keys', 'The StageRig Clavinet through a phaser, slowly swirling: seventies soul and fusion'),
    own('StageRig Clavinet - Chorus', 'Pianos & Keys', 'The StageRig Clavinet spread wide by a chorus: the glossy pop and funk of the eighties'),
    own('StageRig Clavinet - Mellow', 'Pianos & Keys', 'The StageRig Clavinet with the top rolled off: round and woody, for ballads, reggae and quiet comping'),
    # the StageRig Rhodes: a tine piano fitted key by key, and nine sounds of it through effects (tools/sound-export.py);
    # every one has the same Bass, Treble, Bark, Tremolo and Room knobs after its own
    own('StageRig Rhodes', 'Pianos & Keys', "A tine electric piano modelled key by key: every tine with its own overtones, bark under a hard touch, the hammer's thud and the damper; dry and direct like the instrument's own output, with tremolo and a room waiting on their switches, on Dussek"),
    own('StageRig Rhodes - Suitcase', 'Pianos & Keys', 'The suitcase model through its own amplifier: deep bass, soft mids and the wide tremolo that moves from speaker to speaker'),
    own('StageRig Rhodes - Bright Bell', 'Pianos & Keys', 'The glassy eighties electric piano: bass thinned, the bell of every tine lifted, spread by a chorus; ballads and pop'),
    own('StageRig Rhodes - Phaser', 'Pianos & Keys', 'A Rhodes through a slow phaser: the sound of seventies soul, jazz-rock and quiet late-night ballads'),
    own('StageRig Rhodes - Chorus', 'Pianos & Keys', 'A Rhodes widened by a chorus: warm and shimmering, for pop, neo-soul and smooth jazz'),
    own('StageRig Rhodes - Driven', 'Pianos & Keys', 'A Rhodes pushed into a small valve amplifier: it growls and barks when you dig in; funk, fusion and rock'),
    own('StageRig Rhodes - Wah', 'Pianos & Keys', 'A Rhodes through a wah pedal: give the Wah knob to an expression pedal for the electric jazz and funk of the early seventies'),
    own('StageRig Rhodes - Auto-Wah', 'Pianos & Keys', 'A Rhodes through an envelope filter: the harder the key, the wider it opens; funk comping that talks'),
    own('StageRig Rhodes - Mellow', 'Pianos & Keys', 'A Rhodes with the top rolled off: round, dark and close, for ballads and quiet comping'),
    own('StageRig Rhodes - Dreamy', 'Pianos & Keys', 'A Rhodes drifting in a slow wide tremolo, a chorus and a long room: intros, film cues and anything that should float'),
    own('Modelled Concert Harp', 'Guitars', 'A concert harp, on Dussek', 'hall'),
    own('Modelled Celtic Harp', 'Guitars', 'A Celtic lever harp, on Dussek', 'hall'),
    own('Modelled Vibraphone', 'Mallets & Bells', 'A vibraphone with its motor running, on Dussek', 'room'),
    own('Modelled Marimba', 'Mallets & Bells', 'A marimba, on Dussek', 'room'),
    # Weidinger's blown instruments (Dussek's brass plugin, a preview its maker calls experimental): keys that
    # overlap slur, a gap tongues, a chord is a section; the mod wheel adds air. Knobs: offline-sounds.py
    own('Modelled Trumpet', 'Brass', 'A trumpet that is played, not sampled: overlap keys to slur, lift to tongue, a chord is a section; '
        'with Solo on, hold a key and tap another for a lip trill; knobs for brightness, attack, vibrato, air, growl and flutter; the mod wheel is its vibrato (StageRig 0.1.208 or later), on Weidinger', 'hall'),
    own('Modelled French Horn', 'Brass', 'A French horn that slurs and tongues as you play; the mod wheel is its vibrato (StageRig 0.1.208 or later), on Weidinger', 'hall'),
    own('Modelled Trombone', 'Brass', 'A tenor trombone that slurs and tongues as you play; the mod wheel is its vibrato (StageRig 0.1.208 or later), on Weidinger', 'hall'),
    own('Modelled Bass Trombone', 'Brass', 'A bass trombone that slurs and tongues as you play; the mod wheel is its vibrato (StageRig 0.1.208 or later), on Weidinger', 'hall'),
    own('Modelled Tuba', 'Brass', 'A tuba that slurs and tongues as you play; the mod wheel is its vibrato (StageRig 0.1.208 or later), on Weidinger', 'hall'),
    own('Modelled Clarinet', 'Woodwinds', 'A clarinet that slurs and tongues as you play; the mod wheel is its vibrato (StageRig 0.1.208 or later), on Weidinger', 'hall'),
    own('Modelled Alto Sax', 'Woodwinds', 'An alto saxophone that slurs and tongues as you play, dark when soft and bright when loud as a player\'s lip shapes the reed; the mod wheel is its vibrato (StageRig 0.1.208 or later), on Weidinger', 'hall'),
    # Aeolus's pipe organ, stops drawn (it has a church of its own: no reverb here)
    own('Pipe Organ Full', 'Organs', 'The full organ: principals, mixtures and reeds, on Aeolus'),
    own('Pipe Organ Principals', 'Organs', 'A hymn organ: the principals, 8, 4 and 2 foot, on Aeolus'),
    own('Pipe Organ Flutes', 'Organs', 'Soft flutes, for a quiet verse, on Aeolus'),
    own('Pipe Organ Celeste', 'Organs', 'String pipes with a slow celeste shimmer, on Aeolus'),
    own('Pipe Organ Trumpet', 'Organs', 'The organ trumpet, for a fanfare or a tune, on Aeolus'),
    # Six Sines' own factory patches (MIT): modern FM
    own('Six Sines Electric Piano', 'Pianos & Keys', 'A modern FM electric piano, on Six Sines', 'room'),
    own('Six Sines Organ', 'Organs', 'An FM organ, on Six Sines', 'room'),
    own('Six Sines Marimba', 'Mallets & Bells', 'A bubbly FM marimba, on Six Sines', 'room'),
    own('Six Sines Bell Pad', 'Synths', 'Bells that bloom into a pad, on Six Sines', 'hall'),
    own('Six Sines Pad', 'Synths', 'A wide film-score pad, on Six Sines', 'hall'),
    own('Six Sines Strings', 'Strings', 'FM strings, on Six Sines', 'hall'),
    own('Six Sines Bass', 'Bass', 'A classic four-operator FM bass, on Six Sines'),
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


FIRST = {'StageRig Grand 3'}


def out_file(exports, name):
    return os.path.join(exports, name + '.json')


def spec(exports):
    os.makedirs(exports, exist_ok=True)
    path = os.path.join(exports, 'spec.txt')
    with open(path, 'w') as f:
        f.write('# StageRig Plugins ready sounds: EngineTest STAGERIG_TEST_EXPORT_SOUND=%s\n' % path)
        for name, _, _, line, _ in SOUNDS:
            if not line.startswith(('OBXF|', 'ODIN|', 'OWN|')):
                f.write('%s|%s\n' % (line, out_file(exports, name)))
        f.write('VST3|%s/vst3/OB-Xf.vst3||%s\n' % (PACK, out_file(exports, OBXF_INIT)))
        f.write('VST3|%s/vst3/Odin2.vst3||%s\n' % (PACK, out_file(exports, ODIN_INIT)))
    print(path)


def reverb(kind):
    return {'plugin': REVERBS[kind], 'state': '', 'bypassed': False}


def write(exports):
    levels = (lv.take(sys.argv[sys.argv.index('--level') + 1], lambda path: '/StageRig Plugins/Sounds/' in path)
              if '--level' in sys.argv else lv.read())
    here = os.path.join(PACK, 'Sounds')
    os.makedirs(here, exist_ok=True)
    for name, kind, about, line, rev in SOUNDS:
        e = (obxf_export(exports, line[5:]) if line.startswith('OBXF|') else
             odin_export(exports, line[5:]) if line.startswith('ODIN|') else json.load(open(out_file(exports, name))))
        slot = e['slot']
        # The export names the plugin by where it was on the building computer; StageRig
        # finds a VST3 by its uniqueId and an LV2 by its URI, so only the bundle's name stays
        # (and nobody's home folder goes into a release)
        slot['plugin'] = re.sub(r'file="([^"]*/)?([^"/]+\.(vst3|clap)(\|[^"/]*)?)"', r'file="\2"', slot['plugin'])
        slot['plugin'] = re.sub(r'(fileTime|infoUpdateTime)="[0-9a-f]+"', r'\1="0"', slot['plugin'])
        assert os.path.expanduser('~') not in json.dumps(slot), name
        lv.turn([slot], levels.get(name, 0.0))
        # an export's own effects (clav.py) come before the reverb
        # and its 'after' ones after it
        program = {'name': name, 'slots': [slot], 'effects': e.get('effects', []) + ([reverb(rev)] if rev else []) + e.get('after', []), 'mappings': []}
        if e.get('panel'): program['panel'] = e['panel']           # its knobs (offline-sounds.py, clav.py)
        for k in e.get('panel', []):                               # a switch that starts off: what it switches starts off
            for t in k['targets']:
                if k.get('switch') and t['paramId'] == '#on' and t['effect'] >= 0: program['effects'][t['effect']]['bypassed'] = k['value'] < 0.5
        sound = {'stagerigSound': 1, 'name': name, 'kind': kind, 'about': about, 'program': program}
        if name in FIRST: sound['first'] = True                    # heads its kind in the Ready sound menu
        with open(os.path.join(here, name + EXT), 'w') as f:
            json.dump(sound, f, indent=1)
    print('wrote', len(SOUNDS), 'sounds in', here)
    print('copied', files(here), 'sounds made in StageRig')


def files(here):
    """The sounds made and finished in StageRig, as they are (tools/plugin-sound-files): their
    instruments, effects, knobs, pedal mappings and levels are the ones they were heard
    with. The eight tonewheel organs came this way, from the community library, where they
    were first shared; a sound of one instrument without mappings goes by sound-export.py."""
    made = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'plugin-sound-files')
    names = {s[0] for s in SOUNDS}
    n = 0
    for f in sorted(os.listdir(made)):
        if not f.endswith(EXT): continue
        text = open(os.path.join(made, f)).read()
        sound = json.loads(text)
        assert sound['stagerigSound'] == 1 and sound['name'] + EXT == f and sound['name'] not in names, f
        assert os.path.expanduser('~') not in text and '/home/' not in text, f
        with open(os.path.join(here, f), 'w') as out:
            json.dump(sound, out, indent=1)
        n += 1
    return n


if __name__ == '__main__':
    {'spec': spec, 'write': write, 'files': lambda sounds: print('copied', files(sounds))}[sys.argv[1]](os.path.abspath(sys.argv[2]))
