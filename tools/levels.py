"""How far each ready sound is turned to be as loud as the rest (levels.json).

StageRig's EngineTest with STAGERIG_TEST_LEVELS=<folder> STAGERIG_TEST_LEVELS_MATCH=1
plays every sound note by note over its keys and prints "MATCH <dB> <file>": how
much further to turn it, by how loud it is to the ear (StageRig's Source/Loudness.h).
"""
import json, os

LEVELS = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'levels.json')
EXT = '.stagerig-sound'
MOST = 30.0

def read():
    return json.load(open(LEVELS)) if os.path.exists(LEVELS) else {}

def take(log, wanted=lambda path: True):
    levels = read()
    for line in open(log, errors='replace'):
        if line.startswith('MATCH '):
            _, db, path = line.rstrip('\n').split(' ', 2)
            name = os.path.basename(path)[:-len(EXT)]
            if wanted(path) and '/build/old/' not in path:
                levels[name] = round(max(-MOST, min(MOST, levels.get(name, 0.0) + float(db))), 1)
    json.dump(levels, open(LEVELS, 'w'), indent=1, sort_keys=True)
    return levels

def turn(slots, by):
    """As the instruments' own level as far as that goes (12 dB up, what every StageRig
    knows), and the rest as matchDb, which is under the level and goes further.
    The same split for every layer, so a layered sound keeps its balance."""
    gains = [s.get('gainDb', 0.0) for s in slots]
    level = min(12.0 - max(gains + [0.0]), by)
    rest = round(by - level, 1)
    for s in slots:
        s['gainDb'] = round(s.get('gainDb', 0.0) + level, 1)
        if rest: s['matchDb'] = round(s.get('matchDb', 0.0) + rest, 1)
