"""The free plugins in the StageRig Plugins pack: what each is, where its Linux
build and its source come from, and which of its files go in the pack.

Every plugin here is free software (GPL, LGPL or MIT), so StageRig Sounds may
pass it on, as long as the source goes with it: build-plugins.py --sources
puts the source of each, at the version below, beside the pack in a release.

One format per plugin, so StageRig lists each plugin once: VST3 for the ones
made with JUCE, LV2 for the rest (and for Dragonfly, whose LV2 the ready sounds
name); VST3 for Dussek, which finds its instruments inside that bundle, and
CLAP for Six Sines, the one format that tells StageRig what its patches are. `take` is (path in the download, folder in the pack); a path may be a
glob. Linux x86_64 only, for now.

A version changes here, with its sha256: build-plugins.py refuses a download
whose checksum differs, so what a release ships is what was tested. An entry
with `build` has no download: it is compiled from its repository at `ref`."""

GH = 'https://github.com/'
X42 = 'https://x42-plugins.com/x42/linux/'   # not for plugins with a window: see build='x42'

PLUGINS = [
    # ---- Instruments
    dict(key='surge-xt', name='Surge XT', version='1.3.4', maker='The Surge Synth Team', licence='GPL-3.0-or-later',
         kind='instrument', about='A synthesizer with about 2,500 factory sounds: pads, leads, basses, keys; and its effects as a plugin of their own',
         url=GH + 'surge-synthesizer/releases-xt/releases/download/1.3.4/surge-xt-linux-x86_64-1.3.4.tar.gz',
         sha256='fdd578eea384f5ec1b40cd26936b213dc75438a18a787b21227f941d2a680ecd',
         take=[('lib/vst3/Surge XT.vst3', 'vst3'), ('lib/vst3/Surge XT Effects.vst3', 'vst3'),
               # Surge looks for a SurgeXTData folder in every folder above its plugin
               ('share/surge-xt', 'SurgeXTData')],
         repo='surge-synthesizer/surge', ref='release_xt_1.3.4',
         source=GH + 'surge-synthesizer/releases-xt/releases/download/1.3.4/surge-src-1.3.4.tar.gz'),
    dict(key='dexed', name='Dexed', version='1.1.1', maker='Pascal Gauthier and contributors', licence='GPL-3.0',
         kind='instrument', about='The Yamaha DX7: FM electric pianos, bells and basses, and every DX7 cartridge there is',
         url=GH + 'asb2m10/dexed/releases/download/v1.1.1/Dexed-1.1.1-lnx.zip',
         sha256='54127bb66a88e5dff23001d2c4141b47da233f71290b02be070e3f7326cb7ba6',
         take=[('Dexed.vst3', 'vst3')],
         repo='asb2m10/dexed', ref='v1.1.1',
         source=GH + 'asb2m10/dexed/releases/download/v1.1.1/dexed-source-c314161.tar.gz'),
    dict(key='ob-xf', name='OB-Xf', version='1.0.3', maker='The Surge Synth Team, after OB-Xd by Vadim Filatov', licence='GPL-3.0',
         kind='instrument', about='The Oberheim OB-X: analog brass, strings and pads, with its 488 factory patches',
         url=GH + 'surge-synthesizer/OB-Xf/releases/download/v1.0.3/ob-xf-Linux-v1.0.3.zip',
         sha256='72b60c83cf6426337031df744c34a047104a9d95f1feaf6cd048ecfa39f74c96',
         take=[('obxf_products/OB-Xf.vst3', 'vst3')],
         repo='surge-synthesizer/OB-Xf', ref='v1.0.3',
         source=GH + 'surge-synthesizer/OB-Xf/releases/download/v1.0.3/ob-xf-source-1223e6f.tar.gz',
         # Its 488 factory patches and its themes, published beside the plugin
         extras=[dict(url=GH + 'surge-synthesizer/OB-Xf/releases/download/v1.0.3/ob-xf-assets-v1.0.3.zip',
                      sha256='6d324e520694167f22dc97912088bafea52bb6e348916056482a5f79434c6ec0',
                      take=[('Surge Synth Team/OB-Xf', 'Plugin data/Surge Synth Team/OB-Xf')])],
         # OB-Xf reads them only from here: installing links the folder there, if it is not there already
         data=[dict(folder='Plugin data/Surge Synth Team/OB-Xf', user='~/.local/share/Surge Synth Team/OB-Xf',
                    system='/usr/share/Surge Synth Team/OB-Xf')]),
    dict(key='odin2', name='Odin 2', version='2.4.1', maker='TheWaveWarden', licence='GPL-3.0',
         kind='instrument', about='A big analog-style synthesizer, with its 260 factory presets',
         # Filed under the "NightlyDevel" release, but its Odin2.so is byte for byte
         # the one in the maker's own 2.4.1 package (thewavewarden.com, on Dropbox)
         url=GH + 'TheWaveWarden/odin2/releases/download/NightlyDevel/Odin2.4.1Linux.zip',
         sha256='462c4fffda99ff91a6c362d8cf41616b50807778ae7a96471753046a799aed63',
         take=[('Odin2.vst3', 'vst3')],
         repo='TheWaveWarden/odin2', ref='v2.4.1',
         # Its 260 factory presets, which the maker's installer copies from its repository
         extras=[dict(url='https://codeload.github.com/TheWaveWarden/odin2/tar.gz/refs/tags/v2.4.1', file='odin2-2.4.1.tar.gz',
                      sha256='3acc6f28c19fbde70a503c2ef7ffb961bdc5ef8292ccbdfeb2894d490a5428e6',
                      take=[('odin2-2.4.1/assets/Soundbanks/Factory Presets', 'Plugin data/odin2/Factory Presets')])],
         # Odin 2 reads them only from each user's own folder (no system one)
         data=[dict(folder='Plugin data/odin2/Factory Presets', user='~/.local/share/odin2/Soundbanks/Factory Presets')]),
    dict(key='monique', name='Monique', version='2024-08-07 (df7d339)', maker='Thomas Arndt; the Surge Synth Team', licence='GPL-3.0 or MIT',
         kind='instrument', about='An expressive monophonic synthesizer for leads and basses',
         url=GH + 'surge-synthesizer/monique-monosynth/releases/download/Nightly/MoniqueMonosynth-2024-08-07-df7d339-Linux.zip',
         sha256='a9a9a9b42e111bd41ee24157368ca2499cace806c505f7f8ccd9aeec03f251b7',
         take=[('monique_products/MoniqueMonosynth.vst3', 'vst3')],
         repo='surge-synthesizer/monique-monosynth', ref='df7d339',
         source=GH + 'surge-synthesizer/monique-monosynth/releases/download/Nightly/source-monique-monosynth-df7d339.tar.gz'),
    dict(key='ripplerx', name='RipplerX', version='1.5.19', maker='tiagolr', licence='GPL-3.0',
         kind='instrument', about='Physically modelled struck and plucked sounds: marimbas, bells, drums, strings',
         url=GH + 'tiagolr/ripplerx/releases/download/v1.5.19/ripplerx-linux-v1.5.19.zip',
         sha256='3b8ab9add298d2c77a1f81b6b63e4a668a79bf7f1b67edb063165010c9bec166',
         take=[('ripplerx-linux/VST3/RipplerX.vst3', 'vst3')],
         repo='tiagolr/ripplerx', ref='v1.5.19'),
    dict(key='jc303', name='JC303', version='0.14.1', maker='midilab, after Open303 by Robin Schmidt', licence='GPL-3.0',
         kind='instrument', about='The Roland TB-303 acid bass',
         url=GH + 'midilab/jc303/releases/download/v0.14.1/jc303-0.14.1-linux_x64-plugins.zip',
         sha256='9c85a7df9389f9ad5ea3f52cda980fa93aa4fefcf1b61f2ee6f0f5660f1deff8',
         take=[('JC-303_Linux_X64-0.14.1/VST3/JC303.vst3', 'vst3')],
         repo='midilab/jc303', ref='v0.14.1'),
    dict(key='geonkick', name='Geonkick', version='3.9.1', maker='Iurie Nistor (Quamplex)', licence='GPL-3.0',
         kind='instrument', about='Synthesized kicks, snares and percussion',
         url=GH + 'quamplex/geonkick/releases/download/v3.9.1/GNULinux_binaries_v3.9.1_basic.zip',
         sha256='35107da8c32f46c69ca546b1ef7c98e40f0c3570b017b70dd618161c576abdd8',
         take=[('GNULinux_binaries_v3.9.1_basic/lib/lv2/geonkick.lv2', 'lv2')],
         repo='quamplex/geonkick', ref='v3.9.1'),
    dict(key='setbfree', name='setBfree', version='0.8.17', maker='Robin Gareus, Will Panther and Fredrik Kilander', licence='GPL-2.0-or-later',
         kind='instrument', about='The Hammond B3 organ with drawbars and a Leslie speaker',
         build='x42', take=[('b_synth.lv2', 'lv2')],
         repo='pantherb/setBfree', ref='v0.8.17'),
    dict(key='stringmachine', name='String Machine', version='0.1.0 (188082d)', maker='Jean Pierre Cimalando', licence='BSL-1.0',
         kind='instrument', about='The 1970s string ensemble keyboard (the Solina sound), with its chorus',
         # The maker's own Linux build, from the commit its "automatic" release was made from
         url=GH + 'jpcima/string-machine/releases/download/automatic/string-machine-linux64.zip',
         sha256='2e4e30b9c0232a2aaeffcf81cae4a92de5caa847a0d09cdb81b7a4ae2c27809b',
         take=[('string-machine-linux64/string-machine.lv2', 'lv2')],
         repo='jpcima/string-machine', ref='188082dd0beb9a3c341035604841c53675fe66c4'),
    dict(key='avldrums', name='AVL Drumkits', version='0.7.6', maker='Robin Gareus; drum samples by Glen MacArthur (AV Linux)', licence='GPL-2.0-or-later (samples CC-BY-SA 4.0)',
         kind='instrument', about='Two acoustic drum kits on the General MIDI keys',
         build='x42', take=[('avldrums.lv2', 'lv2')],
         repo='x42/avldrums.lv2', ref='v0.7.6'),
    dict(key='gmsynth', name='x42 General MIDI Synth', version='0.6.4', maker='Robin Gareus; sounds from GeneralUser GS 2.0.2 by S. Christian Collins', licence='GPL-2.0-or-later (GeneralUser GS: its own licence, free to use, modify and pass on)',
         kind='instrument', about='All 128 General MIDI instruments and drums: for backing tracks and MIDI files',
         url=X42 + 'x42-gmsynth-v0.6.4-x86_64.tar.gz',
         sha256='10c74d47d586929a74c092b0caa5234811d33267e47737272dbd093026035afc',
         take=[('x42-gmsynth/gmsynth.lv2', 'lv2')],
         repo='x42/gmsynth.lv2', ref='v0.6.4',
         # Its sounds are GeneralUser GS (gmsynth.lv2/GeneralUser_LV2.sf2), not FluidR3 as this said before 1.21
         credit=['Its sounds are GeneralUser GS 2.0.2 by S. Christian Collins (schristiancollins.com/generaluser),',
                 'which may be used without restriction for music, private or commercial, and passed on',
                 'or changed in software; its licence is in sf2/README of the plugin\'s source.']),

    dict(key='kr106', name='Ultramaster KR-106', version='2.5.13', maker='Kayrock Screenprinting, after the Ultramaster Group\'s KR-106', licence='GPL-3.0',
         kind='instrument', about='The Roland Juno-6, Juno-60 and Juno-106: warm pads, strings and basses through that chorus, with the Junos\' factory patches',
         url=GH + 'kayrockscreenprinting/ultramaster_kr106/releases/download/v2.5.13/KR106-Linux.zip',
         file='KR106-Linux-2.5.13.zip',
         sha256='a594943be8b98dc14a762203e92f4ca0e2703429fbab03cc9a1dc9790264ef64',
         take=[('Ultramaster KR-106.vst3', 'vst3')],
         repo='kayrockscreenprinting/ultramaster_kr106', ref='v2.5.13',
         credit=['Its factory patches are the Juno-60\'s and Juno-106\'s own, by Roland Corporation,',
                 'as the plugin carries them. Roland and Juno are trademarks of Roland Corporation.',
                 'On request of a rights holder it is removed.']),
    dict(key='dussek', name='Dussek', version='0.5.1', maker='Christian Friedrich Coors', licence='AGPL-3.0-or-later (instruments CC BY 4.0, Upright C CC BY-SA 4.0)',
         kind='instrument', about='Physically modelled pianos, harpsichords, a clavichord, a clavinet, a tine electric piano, harps and mallets: no samples, so it loads in about a second. With it Weidinger, its brass: a trumpet, a horn, trombones and a tuba, and its reeds, a clarinet and an alto saxophone',
         # Built here (tools/source-builds/dussek.sh, after dussek.patch): its maker's 0.5.1 (its Bass
         # hardness, which the StageRig Piano's Sparkle knob turns, came from here) with four added
         # controls for a piano's voicing along the keys (Bass level, Treble level, Treble knock,
         # Knock tone: taken by its maker, ccoors/dussek#7 and #9), with one piano made from its Grand A,
         # Grand K; and Weidinger, the brass plugin built from the same source, with lip trills
         # (ccoors/dussek#8, with its quick-slur fix) and an alto saxophone whose lip closes its reed for soft notes (offered
         # to its maker with the lip it plays by, ccoors/dussek#10).
         build='dussek',
         take=[('dussek-linux/dussek.vst3', 'vst3'),
               ('dussek-linux/weidinger.vst3', 'vst3'),
               ('dussek-linux/THIRD-PARTY-NOTICES.txt', 'licences/dussek/THIRD-PARTY-NOTICES.txt')] +
              # Each looks for its instruments in its bundle's Resources: the brass (and the
              # clarinet) are Weidinger's, a second plugin its maker calls a preview
              [('dussek-linux/instruments/' + i, 'vst3/weidinger.vst3/Contents/Resources/instruments/' + i) for i in
               'alto_sax bass_trombone clarinet horn tenor_trombone trumpet tuba'.split()] +
              [('dussek-linux/instruments/' + i, 'vst3/dussek.vst3/Contents/Resources/instruments/' + i) for i in
               '''balafon bells chimes clavichord crotales dantranh flemish french glockenspiel glockenspiel_b
                  grand_a grand_b grand_c grand_d grand_e grand_f grand_g grand_h grand_i grand_k guitar handchimes harp
                  harpsichord harpsichord_e harpsichord_f italian kalimba leverharp marimba mavembe mbira nyunga
                  psaltery strumstick tongue_drum upright_a upright_b upright_c upright_d vibraphone xylophone'''.split()],
         # and Grand L, Grand K with every key set again one by one: too many numbers for the build script, so
         # the instrument itself is kept here (tools/source-builds/)
         own=[('dussek-instruments/grand_l', 'vst3/dussek.vst3/Contents/Resources/instruments/grand_l'),
              # a clavinet made from its clavichord: one string a key, heard by a pickup
              ('dussek-instruments/clavinet', 'vst3/dussek.vst3/Contents/Resources/instruments/clavinet'),
              # Grand M, Grand L fitted again key by key (StageRig Grand 3), and the StageRig Clavinet, that clavinet
              # fitted key by key: both need the engine as dussek.patch makes it (each partial's own decay, touch and phase)
              ('dussek-instruments/grand_m', 'vst3/dussek.vst3/Contents/Resources/instruments/grand_m'),
              ('dussek-instruments/clavinet_k', 'vst3/dussek.vst3/Contents/Resources/instruments/clavinet_k'),
              # the StageRig Rhodes, a tine piano fitted key by key as a bar instrument; needs the patch's touch curves (touch_points)
              ('dussek-instruments/rhodes_k', 'vst3/dussek.vst3/Contents/Resources/instruments/rhodes_k')],
         repo='ccoors/dussek', ref='v0.5.1',
         credit=['Each instrument was measured from freely licensed recordings of a real one; who made',
                 'them is in LICENSE.md in its folder, in dussek.vst3/Contents/Resources/instruments.',
                 'Built by StageRig Sounds from its source with five added controls (Bass level, Treble level,',
                 'Treble knock, Knock tone, Mid hardness) and two added pianos, Grand K, made from its Grand A,',
                 'Grand L, made from Grand K, Grand M, made from Grand L, a clavinet made from its clavichord and the StageRig',
                 'Clavinet, made from that, and the StageRig Rhodes, a tine piano; the engine also gives each overtone of a key',
                 'its own decay, answer to touch and phase, a key its own thump, a damper that lands and then rests',
                 'lightly, and overtones that rise with the hardness of what plucks: tools/source-builds/dussek.sh, dussek.patch and',
                 'dussek-instruments. Weidinger, its brass plugin, is built with it,',
                 'with an added alto saxophone measured from the University of Iowa MIS recordings.']),
    dict(key='aeolus', name='Aeolus', version='0.3.0', maker='Arthur Benilov, after Aeolus by Fons Adriaensen', licence='GPL-3.0',
         kind='instrument', about='A pipe organ with three manuals, pedals and 54 stops to pull, in a church of its own',
         url=GH + 'Archie3d/aeolus_plugin/releases/download/v0.3.0/Aeolus-vst3-linux-0.3.0.zip',
         sha256='1746f87c18d705c42e9a878467d436f97e007b4312bae92910cf0da91e262670',
         take=[('Aeolus.vst3', 'vst3')],
         repo='Archie3d/aeolus_plugin', ref='v0.3.0',
         leave_out=['asiosdk_2.3.3_2019-06-14']),     # Steinberg's, for Windows: not part of this build
    dict(key='six-sines', name='Six Sines', version='1.2.1', maker='Paul Walker (baconpaul), with factory patches by Kinsey Dulcet and others', licence='MIT (the Linux build GPL-3.0)',
         kind='instrument', about='A modern FM synthesizer: glassy electric pianos, bells, basses and pads, with its 216 factory patches',
         url=GH + 'baconpaul/six-sines/releases/download/v1.2.1/six-sines-Linux-2026-07-20-18ecb36.zip',
         sha256='9b5353eebfec3e462c80ed8c0f53c965e6262bb38537518159cce71de7eace41',
         take=[('six-sines_assets/Six Sines.clap', 'clap'), ('six-sines_assets/LICENSE_GPL3', 'licences/six-sines/LICENSE_GPL3')],
         repo='baconpaul/six-sines', ref='v1.2.1',
         source=GH + 'baconpaul/six-sines/releases/download/v1.2.1/six-sines-source-18ecb36.tar.gz'),

    # Built here from source (tools/source-builds/<key>.sh, in an Ubuntu 22.04
    # container, after <key>.patch): their makers publish no Linux build, and
    # both look for their data in a fixed folder, which the patch makes the
    # folder beside the plugin.
    dict(key='zynaddsubfx', name='ZynAddSubFX', version='3.0.6', maker='Nasca Octavian Paul, Mark McCurry and contributors', licence='GPL-2.0-or-later',
         kind='instrument', about='A deep synthesizer with hundreds of sounds in its banks: choirs, evolving pads, strings, the unusual',
         build='zynaddsubfx', take=[('ZynAddSubFX.lv2', 'lv2')],
         repo='zynaddsubfx/zynaddsubfx', ref='3.0.6'),

    # ---- Effects
    dict(key='calf', name='Calf Studio Gear', version='0.90.9', maker='Krzysztof Foltman, Markus Schmidt, Christian Holschuh and contributors', licence='LGPL-2.1-or-later and GPL-2.0-or-later',
         kind='effect', about='Classic effects and synths: reverb, chorus, phaser, rotary speaker, vintage delay, organ, monosynth',
         build='calf', take=[('calf.lv2', 'lv2')],
         repo='calf-studio-gear/calf', ref='0.90.9'),
    dict(key='dragonfly', name='Dragonfly Reverb', version='3.2.10', maker='Michael Willis and Rob van den Berg', licence='GPL-3.0-or-later',
         kind='effect', about='Halls, rooms, plates and early reflections: the reverbs the ready sounds play through',
         url=GH + 'michaelwillis/dragonfly-reverb/releases/download/3.2.10/dragonfly-reverb-3.2.10-linux-x86_64.tar.xz',
         sha256='59f1593120de82e31dd194e2ab1536af14fec2b3ec6ec45abf6d9c8ac02ef430',
         take=[('dragonfly-reverb-3.2.10/*.lv2', 'lv2')],
         repo='michaelwillis/dragonfly-reverb', ref='3.2.10',
         source=GH + 'michaelwillis/dragonfly-reverb/releases/download/3.2.10/dragonfly-reverb-3.2.10-src.tar.xz'),
    dict(key='airwindows', name='Airwindows Consolidated', version='2026-11-28 (317df39)', maker='Chris Johnson (Airwindows); the Surge Synth Team', licence='MIT (Airwindows), GPL-3.0 (the plugin)',
         kind='effect', about='Hundreds of Airwindows effects in one plugin: reverbs, delays, saturation, EQ, compressors',
         url=GH + 'baconpaul/airwin2rack/releases/download/DAWPlugin/AirwindowsConsolidated-2026-11-28-317df39-Linux.zip',
         sha256='a8571d0fea8f993dc5647c99120cf86486c4bc3d94517902840a0c37b3817822',
         take=[('awcons-products/Airwindows Consolidated.vst3', 'vst3')],
         repo='baconpaul/airwin2rack', ref='317df39',
         source=GH + 'baconpaul/airwin2rack/releases/download/DAWPlugin/airwin2rack-source-317df39.tar.gz'),
    dict(key='lsp', name='LSP Plugins', version='1.2.37', maker='Linux Studio Plugins Project (Vladimir Sadovnikov)', licence='LGPL-3.0-or-later',
         kind='effect', about='Studio effects: equalizers, compressors, limiters, delays, a convolution reverb',
         url=GH + 'lsp-plugins/lsp-plugins/releases/download/1.2.37/lsp-plugins-1.2.37-Linux-x86_64.7z',
         sha256='bbdfbfce4591ea07e7ac9dac0b1aca8ea7ccf9d850aafbf9ac0a347a1340ee55',
         take=[('lsp-plugins-1.2.37-Linux-x86_64/LV2/lsp-plugins.lv2', 'lv2')],
         repo='lsp-plugins/lsp-plugins', ref='1.2.37',
         source=GH + 'lsp-plugins/lsp-plugins/releases/download/1.2.37/lsp-plugins-src-1.2.37.tar.gz'),
    dict(key='chowtape', name='CHOW Tape Model', version='2.11.4', maker='Jatin Chowdhury (Chowdhury DSP)', licence='GPL-3.0',
         kind='effect', about='The warmth, wobble and saturation of analog tape',
         url=GH + 'jatinchowdhury18/AnalogTapeModel/releases/download/v2.11.4/ChowTapeModel-Linux-x64-2.11.4.deb',
         sha256='71aaae1c454ac83ac16b248d4cc99c12bf6d11452a87376fcb6b1e79060e3a5c',
         take=[('usr/lib/vst3/CHOWTapeModel.vst3', 'vst3')],
         repo='jatinchowdhury18/AnalogTapeModel', ref='v2.11.4'),
    dict(key='gxplugins', name='GxPlugins', version='1.0', maker='Hermann Meyer (brummer), of Guitarix', licence='GPL-3.0',
         kind='effect', about='43 guitar pedals and amps from the Guitarix family: overdrives, fuzzes, wahs, tube amps',
         url=GH + 'brummer10/GxPlugins.lv2/releases/download/v1.0/gxplugins_1.0_amd64.deb',
         sha256='2e8afb653e4c243dda9b000faa23fd7cfead7c4c37cbe693235d84f42cd354f7',
         take=[('usr/lib/lv2/gx_*.lv2', 'lv2')],
         repo='brummer10/GxPlugins.lv2', ref='v1.0'),
    dict(key='byod', name='BYOD', version='1.3.0', maker='Jatin Chowdhury (Chowdhury DSP)', licence='GPL-3.0',
         kind='effect', about='Build your own guitar (or Rhodes, or organ) pedalboard: drives, amps, cabinets, modulation, in any order',
         url=GH + 'Chowdhury-DSP/BYOD/releases/download/v1.3.0/BYOD-Linux-x64-1.3.0.deb',
         sha256='c1803ae57b717bab04ef2072c10284bcb7d44fbe352d42645075b0c6875c9aeb',
         take=[('usr/lib/vst3/BYOD.vst3', 'vst3')],
         repo='Chowdhury-DSP/BYOD', ref='v1.3.0'),
    dict(key='chowmatrix', name='ChowMatrix', version='1.3.0', maker='Jatin Chowdhury (Chowdhury DSP)', licence='BSD-3-Clause',
         kind='effect', about='A tree of delays that grows into echoes, shimmer and space',
         url=GH + 'Chowdhury-DSP/ChowMatrix/releases/download/v1.3.0/ChowMatrix-Linux-x64-1.3.0.deb',
         sha256='332749bba2fcfefeb68c105b9f55fd71aa7a8bfb524f592cbb68cc6c0581a767',
         take=[('usr/lib/vst3/ChowMatrix.vst3', 'vst3')],
         repo='Chowdhury-DSP/ChowMatrix', ref='v1.3.0'),
    dict(key='chowcentaur', name='ChowCentaur', version='1.4.0', maker='Jatin Chowdhury (Chowdhury DSP)', licence='BSD-3-Clause',
         kind='effect', about='The Klon Centaur overdrive',
         url=GH + 'jatinchowdhury18/KlonCentaur/releases/download/v1.4.0/ChowCentaur-Linux-x64-1.4.0.deb',
         sha256='abd0fda32e5b45f0b144ac3d4559009e3b837a9be0b859d99a82c4bba9c52303',
         take=[('usr/lib/vst3/ChowCentaur.vst3', 'vst3')],
         repo='jatinchowdhury18/KlonCentaur', ref='v1.4.0'),
    dict(key='zam', name='ZAM Plugins', version='4.5', maker='Damien Zammit', licence='GPL-2.0-or-later',
         kind='effect', about='Compressors, a maximiser, equalizers, saturation, a tube preamp',
         url=GH + 'zamaudio/zam-plugins/releases/download/4.5/zam-plugins-4.5-linux-x86_64.tar.xz',
         sha256='16b022cce2998d11d3dbcf15aa6fe176cd14576cad42250ae8cfc56d1b7add7a',
         take=[('zam-plugins-4.5/*.lv2', 'lv2')],
         repo='zamaudio/zam-plugins', ref='4.5'),
    dict(key='nam', name='Neural Amp Modeler', version='0.2.3', maker='Mike Oliphant, after Steven Atkinson\'s NAM', licence='GPL-3.0',
         kind='effect', about='Guitar and bass amps captured by neural networks, from the free amp models people share',
         url=GH + 'mikeoliphant/neural-amp-modeler-lv2/releases/download/v0.2.3/neural_amp_modeler_lv2_linux_x64.tgz',
         sha256='b866d44f535b770f423f99d1083c03ddbafb07e63ed639d11e7f10c7dffb2f5e',
         take=[('neural_amp_modeler.lv2', 'lv2')],
         repo='mikeoliphant/neural-amp-modeler-lv2', ref='v0.2.3'),
    dict(key='x42-eq', name='x42 Equalizer', version='0.8.13', maker='Robin Gareus', licence='GPL-2.0-or-later',
         kind='effect', about='A parametric equalizer that shows what it does',
         build='x42', take=[('fil4.lv2', 'lv2')],
         repo='x42/fil4.lv2', ref='v0.8.13'),
    dict(key='x42-compressor', name='x42 Compressor', version='0.7.4', maker='Robin Gareus', licence='GPL-2.0-or-later',
         kind='effect', about='A compressor with one knob that matters',
         build='x42', take=[('darc.lv2', 'lv2')],
         repo='x42/darc.lv2', ref='v0.7.4'),
    dict(key='x42-limiter', name='x42 Limiter', version='0.7.3', maker='Robin Gareus', licence='GPL-2.0-or-later',
         kind='effect', about='A limiter that keeps the rig out of clipping',
         build='x42', take=[('dpl.lv2', 'lv2')],
         repo='x42/dpl.lv2', ref='v0.7.3'),
    dict(key='x42-tuner', name='x42 Tuner', version='0.6.10', maker='Robin Gareus', licence='GPL-2.0-or-later',
         kind='effect', about='An instrument tuner',
         build='x42', take=[('tuna.lv2', 'lv2')],
         repo='x42/tuna.lv2', ref='v0.6.10'),
    dict(key='x42-autotune', name='x42 Autotune', version='0.8.11', maker='Robin Gareus, after zita-at1 by Fons Adriaensen', licence='GPL-2.0-or-later',
         kind='effect', about='Pitch correction for a voice, live: to a scale, or to the notes you play',
         build='x42', take=[('fat1.lv2', 'lv2')],
         repo='x42/fat1.lv2', ref='v0.8.11'),
    dict(key='x42-whirl', name='x42 Whirl', version='0.8.17', maker='Robin Gareus, Will Panther and Fredrik Kilander', licence='GPL-2.0-or-later',
         kind='effect', about='setBfree\'s Leslie speaker on its own, for any organ or a guitar',
         build='x42', take=[('b_whirl.lv2', 'lv2')],
         repo='pantherb/setBfree', ref='v0.8.17'),
    dict(key='qdelay', name='QDelay', version='1.2.3', maker='tiagolr', licence='GPL-3.0',
         kind='effect', about='Two delays with tape wobble and saturation, that can duck under what you play',
         url=GH + 'tiagolr/qdelay/releases/download/v1.2.3/qdelay-linux-v1.2.3.zip',
         sha256='c79035db01c072ac338bc5be54cc456588b47307722f3c0667995815c266794b',
         take=[('qdelay-linux/VST3/QDelay.vst3', 'vst3')],
         repo='tiagolr/qdelay', ref='v1.2.3'),
    dict(key='zl-equalizer', name='ZL Equalizer 2', version='1.4.2', maker='ZL Audio', licence='AGPL-3.0',
         kind='effect', about='A dynamic equalizer: it turns a harsh or boomy note down only when it sounds',
         url=GH + 'ZL-Audio/ZLEqualizer/releases/download/1.4.2/ZL.Equalizer.2-1.4.2-Linux-x86-64.zip',
         sha256='2484e7c6037c1e2d2409e5c6cc37c7ae4bbeadc8ec5ab6d1fbbb4084002a5963',
         take=[('VST3/ZL Equalizer 2.vst3', 'vst3')],
         repo='ZL-Audio/ZLEqualizer', ref='1.4.2'),
    dict(key='snaptune', name='SnapTune', version='2.6.0', maker='Nicolas Fernandez', licence='AGPL-3.0',
         kind='effect', about='Pitch correction for a voice, from the hard-tuned effect to natural, with a live mode that adds almost no delay',
         url=GH + 'NicoFerni/snaptune/releases/download/v2.6.0/SnapTune-2.6.0-Linux.tar.gz',
         sha256='553cd642d6c11d4032cfc20488b04a189bbefb3ef55eb7fbb4028b9557f8fc78',
         take=[('SnapTune-2.6.0-Linux/SnapTune.vst3', 'vst3')],
         repo='NicoFerni/snaptune', ref='v2.6.0'),
]


# Soundfonts that are not plugins: StageRig's General MIDI player reads them from
# the pack's Soundfonts folder, and plays GeneralUser-GS.sf2 unless someone chose
# another. `files` is (download, its sha256, where in the pack).
GU = 'https://raw.githubusercontent.com/mrbumpy409/GeneralUser-GS/684543d5e5efaef08d02be50dcda8d552478fa60/'
SOUNDFONTS = [
    dict(key='generaluser-gs', name='GeneralUser GS', version='2.0.3', maker='S. Christian Collins',
         licence='GeneralUser GS License v2.0: free to use without restriction for music, private or commercial; may be passed on and changed',
         about='All 128 General MIDI instruments and the drum kits, made to sound even from one instrument to the next: '
               'the soundfont StageRig\'s General MIDI player plays',
         home='https://www.schristiancollins.com/generaluser',
         files=[(GU + 'GeneralUser-GS.sf2', '9575028c7a1f589f5770fccc8cff2734566af40cd26ed836944e9a5152688cfe',
                 'Soundfonts/GeneralUser-GS.sf2'),
                (GU + 'documentation/LICENSE.txt', '7b32efefdf95ce38a043799f0659853ddc00fbaa14d8c50f0aca16b9b8b405be',
                 'licences/generaluser-gs/LICENSE.txt')]),
]
