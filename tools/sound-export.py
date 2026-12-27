#!/usr/bin/env python3
"""A sound made and fitted in StageRig, as an export the pack is built from.

    sound-export.py <file.stagerig-sound>...      writes plugin-sound-exports/<name>.json

The sound's own effects, its room among them, and its knobs are kept as they
are (so plugin-sounds.py lists it without a reverb of its own); its level is
set to 0 and kept in levels.json instead, where every ready sound's level is.
The StageRig Clavinet, its seven sounds through effects and StageRig Grand 3
came this way: their instruments were fitted key by key by measurement, with
StageRig's engine playing them (source-builds/dussek-instruments).
"""
import json, os, sys
import levels as lv

EXPORTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'plugin-sound-exports')

def main():
    levels = lv.read()
    for path in sys.argv[1:]:
        s = json.load(open(path))
        p = s['program']
        assert len(p['slots']) == 1 and not p.get('mappings'), path
        slot = dict(p['slots'][0])
        levels[s['name']] = round(slot.get('gainDb', 0.0) + slot.pop('matchDb', 0.0), 1)
        slot['gainDb'] = 0.0
        e = {'slot': slot, 'stableId': slot['stableId'], 'soundName': slot['soundName'], 'effects': p['effects'], 'panel': p.get('panel', [])}
        assert os.path.expanduser('~') not in json.dumps(e), path
        with open(os.path.join(EXPORTS, s['name'] + '.json'), 'w') as f:
            json.dump(e, f, indent=1)
        print(s['name'], levels[s['name']], '|', s['kind'], '|', s['about'])
    json.dump(levels, open(lv.LEVELS, 'w'), indent=1, sort_keys=True)

if __name__ == '__main__':
    main()
