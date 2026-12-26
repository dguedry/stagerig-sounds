#!/usr/bin/env python3
"""Makes the Sound Effects library from the recordings fetch.py brought: fourteen kits, one
sound a key from C2 up, as kits.py lists them.

    make.py <CATALOG.csv> <folder fetch.py filled> <out folder>

The out folder is libraries/sound-effects/x, where packs.py takes it from. In it:

    <kit>.sfz               a program for each kit
    Samples/<kit>/          its recordings as FLAC (lossless: the WAVs bit for bit, the
                            Ogg Vorbis ones as they decode; the Crowds stay Ogg Vorbis),
                            named by key and what they are
    Keys.txt                what is on each key
    Sources.txt             where each recording came from and who made it
    licenses/               the licence texts free-sfx-library keeps, for the sources used

The recordings are not edited. Each region's volume= brings the sounds of a kit to one
loudness (by the loud part of each, and never over full scale), and offset= skips the
silence a file starts with (and, in the Crowds, the wait before the crowd gets loud). A sound plays while its key is down and stops when it is
let go; a held sound goes round with a crossfade over its join until then."""
import json, os, shutil, subprocess, sys, urllib.parse, urllib.request
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kits, fetch

LOW = 36
TARGET = -18.0      # dB, the loud part of every sound
CEILING = -1.0      # dB, its peak after volume=
MOST = 18.0         # dB, the most any is turned up
NOTE = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']
AUTHORS = {
    'sfx-kit': 'Wyzowl', 'soundkit': 'Soundza and the original creators of each sound', 'sound-cc0': 'Code for FUKUI',
    'redeclipse-ambience': 'garsipal', 'stargate-sample-pack': 'Fugue State Audio, in the Stargate DAW sample pack',
    'plinkfx': 'Maximilian Feix (plinkfx)', 'freesound': None,
    'lavender-cc0-sounds': None,       # by its pack, below
}
PACKS = [('MMRetroArcade', 'The Motion Monkey'), ('warfork-cc0', 'Team Forbidden (Warfork)'), ('bb - ', 'Ben Burnes'), ('BB_', 'Ben Burnes'), ('Micro Pack', 'Ben Burnes'), ('kenney_', 'Kenney (kenney.nl)'), ('sci-fi-sounds', 'Kenney (kenney.nl)')]
LICENCE = {'sound-cc0': 'CC0 1.0 and the Unlicense'}


def name(key): return '%s%d' % (NOTE[key % 12], key // 12 - 1)


def author(path):
    source, rest = path.split('/')[1], path.split('/')[2]
    if source == 'freesound':
        who, _, title = kits.FREESOUND[int(rest.split('.')[0])]
        return '%s on Freesound, as "%s" (https://freesound.org/s/%s/)' % (who, title, rest.split('.')[0])
    if AUTHORS[source]: return AUTHORS[source]
    for start, who in PACKS:
        if rest.startswith(start): return who
    return 'the %s pack, in the lavender.pet CC0 collection' % rest


def measure(f, crowd=False):
    pr = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-show_streams', '-of', 'json', f], capture_output=True, text=True, check=True).stdout)['streams'][0]
    sr, ch = int(pr['sample_rate']), int(pr['channels'])
    x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-f', 'f32le', '-'], capture_output=True, check=True).stdout, '<f4').reshape(-1, ch)
    m = np.abs(x).max(axis=1)
    peak, fr = float(m.max()), max(1, min(sr // 50, len(x) // 8))        # 20 ms at a time, less in a sound under 160 ms
    e = np.sqrt((x[:len(x) // fr * fr] ** 2).mean(axis=1).reshape(-1, fr).mean(axis=1))
    loud = float(np.sort(e)[int(len(e) * 0.7):].mean())            # its loud third: how loud it seems
    start = max(0, int(np.argmax(m >= peak * 0.005)) - sr // 200)  # silence only (46 dB under the peak), less 5 ms: a riser keeps its rise
    if crowd:       # a goal or an ovation recorded from long before it: started half a second before the crowd is within 12 dB of its loudest
        sec = np.sqrt(np.convolve(e ** 2, np.ones(50) / 50, 'same'))
        start = max(start, int(np.argmax(sec >= loud * 0.25)) * fr - sr // 2)
    rms = lambda a, b: float(np.sqrt((x[start + a:start + b] ** 2).mean() + 1e-20))
    sharp = bool(m[start:start + sr // 20].max() >= peak * 0.5 and rms(0, sr // 20) >= 3 * rms(sr // 20, sr * 3 // 20))   # it starts with a tick or a bang, which a slow fade in would swallow
    return dict(sr=sr, frames=len(x), peak=20 * np.log10(peak), loud=20 * np.log10(loud), start=start if start > sr // 100 else 0, sharp=sharp,
                bits=24 if pr['codec_name'] in ('pcm_s24le', 'pcm_f32le', 'pcm_s32le') else 16)


def main():
    by, dl, out = fetch.paths(sys.argv[1]), sys.argv[2], sys.argv[3]
    if os.path.exists(out): shutil.rmtree(out)
    chart, sources, used = [], [], set()       # used: the sources, and the lavender packs, the kits take from
    for kit, keys in kits.KITS.items():
        os.makedirs(os.path.join(out, 'Samples', kit))
        sfz = ['// StageRig Sounds: %s, a kit of sound effects, one a key from C2 up (Keys.txt says which).' % kit,
               '// Made by tools/sound-effects/make.py from free-sfx-library and Freesound: who made each recording is in Sources.txt.',
               '// A sound plays while its key is down and stops when it is let go; one marked (hold) in Keys.txt goes round until then.', '',
               '<global>amp_veltrack=40 off_mode=fast', '']
        chart += [kit, '-' * len(kit)]
        for i, (label, p) in enumerate(keys):
            key, row = LOW + i, by[p]
            src = os.path.join(dl, row['path'])
            m = measure(src, kit == 'Crowds')
            flac = 'Samples/%s/%d %s.flac' % (kit, key, ''.join(c for c in label if c not in ':,"'))
            if p.startswith('freesound/'):      # long, and Ogg Vorbis already: kept as it is, a sixth of the size it would be as FLAC
                flac = flac[:-5] + '.ogg'
                shutil.copy(src, os.path.join(out, flac))
            else:
                subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-c:a', 'flac', '-compression_level', '8',
                                '-sample_fmt', 's32' if m['bits'] == 24 else 's16', '-bits_per_raw_sample', str(m['bits']), os.path.join(out, flac)], check=True)
            vol = round(min(TARGET - m['loud'], CEILING - m['peak'], MOST), 1)
            held = label in kits.HOLD
            if held:
                xf = min(1.0, 0.1 * (m['frames'] - m['start']) / m['sr'])
                mode = 'loop_mode=loop_continuous loop_start=%d loop_end=%d loop_crossfade=%.2f ampeg_attack=%s ampeg_release=0.3' % (
                    m['start'], m['frames'] - 1, xf, '0.003' if m['sharp'] else '0.05')
            else: mode = 'ampeg_release=0.08'
            sfz.append('<region> key=%d pitch_keytrack=0 sample=%s volume=%.1f%s group=%d off_by=%d %s  // %s' % (
                key, flac, vol, ' offset=%d' % m['start'] if m['start'] else '', key, key, mode, label))
            chart.append('  %-4s %s%s' % (name(key), label, '   (hold)' if held else ''))
            source = row['path'].split('/')[1]
            used |= {source, row['path'].split('/')[2]}
            sources.append('%s / %s (%s)\n    %s\n    by %s, %s' % (kit, label, name(key), row['path'][len('sounds/'):], author(row['path']), LICENCE.get(source, 'CC0 1.0')))
        chart.append('')
        open(os.path.join(out, kit + '.sfz'), 'w').write('\n'.join(sfz) + '\n')
    open(os.path.join(out, 'Keys.txt'), 'w').write(
        'Sound Effects: what is on each key\n==================================\n\nMiddle C is C4. A sound marked (hold) goes round for as long as '
        'its key is held;\nthe others play once, to their end if the key stays down. Letting the key go stops\nany of them.\n\n' + '\n'.join(chart))
    open(os.path.join(out, 'Sources.txt'), 'w').write(
        'The Crowds are from Freesound (https://freesound.org), each one given to the public domain (CC0 1.0)\nby the person who recorded it; the pack holds the site\'s Ogg Vorbis preview of each. Every other\n'
        'recording is from free-sfx-library (https://github.com/Robj1925/free-sfx-library,\nas it was at %s), which gathered them from these '
        'makers. Each is\nCC0 1.0, public domain or under the Unlicense: free for any use, with no credit owed.\nThank you to them all.\n\n' % fetch.COMMIT + '\n\n'.join(sources) + '\n')
    # The licence texts of the sources used, as free-sfx-library keeps them
    tree = json.loads(urllib.request.urlopen('https://api.github.com/repos/Robj1925/free-sfx-library/git/trees/%s?recursive=1' % fetch.COMMIT).read())['tree']
    keep = lambda t: t.split('/')[1] in used and (t.count('/') == 2 or t.split('/')[1] != 'lavender-cc0-sounds' or t.split('/')[2] in used)
    for t in tree:
        path = t['path']
        if t['type'] == 'blob' and (path in ('LICENSE', 'LICENSE-NOTES.md') or path.startswith('licenses/') and keep(path)):
            to = os.path.join(out, 'licenses', 'free-sfx-library', path[len('licenses/'):] if path.startswith('licenses/') else path)
            os.makedirs(os.path.dirname(to), exist_ok=True)
            urllib.request.urlretrieve(fetch.RAW + urllib.parse.quote(path), to)
    print(out)


if __name__ == '__main__':
    main()
