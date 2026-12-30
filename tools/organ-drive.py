"""The Drive knob of the three overdriven organs, heard while playing: setBfree listens for its
amplifier's gains on no controller until its state names one (StageRig turns them by CC 21 and 22).
    fix.py <in folder> <out folder>"""
import json,sys,os,jb
LINES='C midi.controller.upper.21=overdrive.inputgain\nC midi.controller.upper.22=overdrive.outputgain'
src,out=sys.argv[1],sys.argv[2]; os.makedirs(out,exist_ok=True)
for n in ['Rock Organ','Blues Organ','Hammond B3 (Whirl)']:
    s=json.load(open(f'{src}/{n}.stagerig-sound')); sl=s['program']['slots'][0]
    t=jb.decode(sl['state']).decode('latin1')
    assert t.count('C whirl.bypass=1')==1 and 'midi.controller.upper.21' not in t, n
    t=t.replace('C whirl.bypass=1','C whirl.bypass=1\n'+LINES)
    sl['state']=jb.encode(t.encode('latin1'))
    json.dump(s,open(f'{out}/{n}.stagerig-sound','w'),indent=1); print('fixed',n)
