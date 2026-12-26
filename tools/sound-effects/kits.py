"""What is on each key of the Sound Effects kits: (what the player reads, where it is in
free-sfx-library's sounds/ folder, without the file's ending; or fs(n), a sound of Freesound's). Keys go up from C2 (36),
one sound a key, in this order. A sound plays while its key is down, once, and stops when the key is
let go; those in HOLD go round for as long as the key is down.

sk = soundkit/sfx, sx = sfx-kit, lv = lavender-cc0-sounds."""
sk, sx, lv = 'soundkit/sfx/', 'sfx-kit/', 'lavender-cc0-sounds/'
SW = lv + 'bb - Slide Whistle (Aug 2021)/'
RT = lv + 'BB_Retail Therapy Sample Pack/'
C1, C2 = lv + '100-CC0-SFX/', lv + '100-cc0-sfx-2/sfx100v2_'
KD = lv + 'kenney_digitalaudio/Audio/'
KS = lv + 'sci-fi-sounds/Audio/'
KV = lv + 'kenney_voiceoverpack/Male/'
RS = lv + '50-CC0-retro-synth-SFX/'
RE = 'redeclipse-ambience/'
MM = lv + 'MMRetroArcadeSoundsPack1_0_5/'
WF = lv + 'warfork-cc0/sounds/'
CM = lv + 'Micro Pack - Cat Meows/Cat Meows - '
KF = lv + 'kenney_voiceoverpack/Female/'
KA = lv + 'kenney_voiceoverfighter/Audio/'
KJ = lv + 'kenney_musicjingles/Audio/'
KC = lv + 'kenney_casinoaudio/Audio/'
PV, PN, PC, PF, PX, PH, PJ = ('plinkfx/%s/' % d for d in ('vehicle', 'nature', 'creature', 'farm', 'explosion', 'horror', 'jingle'))

# The Crowds are from Freesound (freesound.org), each one CC0: the sound's number there, who recorded it,
# their number (the preview's address has it) and what they called it. fetch.py brings the site's
# high-quality Ogg Vorbis preview, which needs no login; the original takes one.
FREESOUND = {
    130568: ('benfree', 2024417, 'RoaringCrowd.wav'),
    829455: ('itmightgetloud', 3625328, 'CRWDReac-SOCCER_Millerntor Stadium Crowd Reaction Goal 01'),
    424354: ('neilraouf', 2639035, 'Milan Derby (Milan vs Inter) at San Siro Stadium'),
    528799: ('D.jones', 11431915, '19 Football Crowd - Reaction To Goal.flac'),
    691975: ('bmadore', 5111753, 'Crowd and field noise before and during homerun hit at MLB baseball stadium'),
    629884: ('kyles', 612689, 'crowd large cheer arena stadium hockey game Montreal Canadiens Habs chant applause whistle.flac'),
    397434: ('FoolBoyMedia', 4019029, 'Crowd Cheer'),
    397435: ('FoolBoyMedia', 4019029, 'Crowd Cheer II'),
    645337: ('fxcv', 10678144, 'concert crowd cheering'),
    455660: ('kyles', 612689, 'applause cheer large ext crowd encore for big concert'),
    455659: ('kyles', 612689, 'applause cheer ext medium crowd enthusiastic whistling for outdoor show'),
    719376: ('SoundsLikeYukon', 1544275, 'Standing ovation at Yukon Arts Centre'),
    324893: ('a user who has since left Freesound', 2104797, 'Crowd Boo.wav'),
    678538: ('mglennsound', 14787385, 'AF Crowd Boo Hiss LOOP.wav'),
    264499: ('noah0189', 3890365, 'Crowd Ooohs and Ahhhs in Excitement'),
    324897: ('a user who has since left Freesound', 2104797, 'Crowd Ouch.wav'),
    439258: ('dreamstobecome', 7758073, 'gasps small crowd.wav'),
    581528: ('HowardV', 1654262, 'live audience comedy show genuine laughter_moderate.wav'),
    383207: ('Kinoton', 2247456, 'Sitcom Laughter 9x, Small Audience'),
    471062: ('Islabonita', 2200015, 'Ambience_before_concert.wav'),
    867051: ('IENBA', 9616576, 'Medium Crowd Walla'),
    702933: ('Robo9418', 15176424, 'Vintage Bar Band Crowd Chanting More'),
}


def fs(n): return 'freesound/%d' % n


KITS = {
    'Stage and Show': [
        ('Stadium applause', sk + 'stadium-crowd-applause'), ('Crowd clapping', sk + 'crowd-clapping'),
        ('Big applause', sx + 'celebration/celebration-applause-big'), ('Small applause', sx + 'celebration/celebration-applause-small'),
        ('Brass fanfare', sk + 'brass-fanfare-stinger'), ('Victory fanfare', sk + 'victory-fanfare-sting'),
        ('Success fanfare', sk + 'success-fanfare'), ('Level-up fanfare', sk + 'level-up-success-fanfare'),
        ('Uplifting stinger', sk + 'uplifting-success-stinger'), ('Short fanfare', RT + 'Fanfare'),
        ('Ba-dum-tss', sk + 'bah-dum-tss-sting'), ('Snare drum roll', sk + 'snare-drumroll'),
        ('Sad trombone', sk + 'fail-party-horn-wah-wah'), ('Sad trombone, low', sk + 'horn-fail-wah-wah-low'),
        ('Game show buzzer', sk + 'game-show-buzzer'), ('Wrong answer buzzer', sk + 'wrong-answer-buzzer-long'),
        ('Sports buzzer', sk + 'sports-buzzer'), ('Right answer ding', sx + 'notifications/notification-success-ding-ding'),
        ('Glockenspiel chime', sk + 'glockenspiel-success-chime'), ('Vibraphone sting', sk + 'vibraphone-sting'),
        ('Harp glissando', sk + 'shimmering-harp-arpeggio'), ('Crash cymbal', sk + 'long-crash-cymbal'),
        ('Reverse cymbal', sk + 'reverse-cymbal-crash'), ('Vinyl scratch', sk + 'vinyl-scratch'),
        ('Record rewind', sk + 'record-rewind-whoosh'), ('Champagne cork', sk + 'champagne-cork-pop'),
        ('Party popper', sk + 'party-popper-pop-with-air-rush'), ('Confetti', sx + 'celebration/celebration-confetti'),
        ('Fireworks', sx + 'celebration/celebration-fireworks'), ('Countdown beeps', sk + 'countdown-beeper'),
    ],
    'Weather and Ambience': [
        ('Thunder', C2 + 'thunder_01'), ('Rolling thunder', 'stargate-sample-pack/fugue-state-audio/found-sounds/thunder'), ('Big thunder', sx + 'cinematic-hits/cinematic-thunder-big'),
        ('Massive thunder', sx + 'cinematic-hits/cinematic-thunder-massive'),
        ('Rain', lv + '40-cc0-water-splash-slime-sfx/loop_rain'), ('Stream', lv + '40-cc0-water-splash-slime-sfx/loop_water_01'),
        ('Running water', lv + '40-cc0-water-splash-slime-sfx/loop_water_02'), ('Water lapping', lv + '40-cc0-water-splash-slime-sfx/loop_water_03'),
        ('Bubbling', lv + '40-cc0-water-splash-slime-sfx/loop_bubbles_02'), ('Dripping cave', RE + 'water_drops'),
        ('Wind', RE + 'eerie_wind'), ('Fire', RE + 'fire_loop'), ('City', RE + 'city_15'), ('City at night', RE + 'city_16'),
        ('Highway', C2 + 'loop_highway'), ('Building site', C2 + 'loop_construction_site'),
        ('Eerie place', RE + 'eerie_ambience'), ('Ominous drone', RE + 'ominous'), ('Alien world', RE + 'alien_world'),
        ('Distant battle', RE + 'war_distant'), ('Fireworks display', lv + '25-CC0-bang-sfx/fw_loop'),
        ('Record crackle', lv + 'Micro Pack - Record Fuzzies/Classic Record Fuzz'), ('Alarm', RE + 'alarm'),
    ],
    'Comedy and Cartoon': [
        ('Slide whistle down', SW + 'Fast Drop'), ('Slide whistle up', SW + 'Fast Rise'),
        ('Slide whistle up and down', SW + 'Fast Rise Fall'), ('Slide whistle down and up', SW + 'Fast Fall Rise'),
        ('Slide whistle wobbling down', SW + 'Wobble Drop'), ('Slide whistle wobbling up', SW + 'Wobble Rise'),
        ('Slide whistle long fall', SW + 'Tone Drop Fast'), ('Slide whistle bouncing', SW + 'Bounce Up and Down'),
        ('Slide whistle, drunk', SW + 'Drunk 1'), ('Slide whistle flutter', SW + 'Flutter Drop'),
        ('Boing', RT + 'Boyioioing 1'), ('Boing 2', RT + 'Boyioioing 2'), ('Boing 3', RT + 'Boyioioing 3'),
        ('Spring', C1 + 'spring_01'), ('Spring 2', C1 + 'spring_05'), ('Bouncy ball', RT + 'Bouncy Ball 1'),
        ('Bounce', sx + 'bounce-spin-zoom/move-bounce'), ('Spin', sx + 'bounce-spin-zoom/move-spin'),
        ('Balloon pop', sk + 'cartoon-balloon-pop'), ('Pop up', sk + 'cartoon-pop-up-appearance'),
        ('Wink', sk + 'cartoon-wink-sparkle'), ('Squeak', sk + 'popping-squeak'), ('Cork pop', sk + 'pop-lip-cork'),
        ('Mouth pop', sk + 'clean-mouth-pop'), ('Inflate', sx + 'shape-changes/transform-inflate'),
        ('Deflate', sx + 'shape-changes/transform-deflate'), ('Fall', sx + 'notifications/notification-failure-fall'),
        ('Wobble', sx + 'notifications/notification-failure-wobble'), ('Tumble down the stairs', RT + 'Tiny Wooden Dummy Tumbles Down Staircase'),
        ('Crash and tinkle', lv + '75-cc0-breaking-falling-hit-sfx/bfh1_glass_breaking_01'),
        ('Burp', lv + '80-CC0-creature-SFX/burp_01'), ('Snore', lv + '80-CC0-creature-sfx-2/snore_02'),
        ('Splat', lv + '40-cc0-water-splash-slime-sfx/slime_01'), ('Toilet flush', C1 + 'toilet_01'),
        ('Laugh', 'sound-cc0/wahaha'), ('Finger snap', sk + 'finger-snap'),
    ],
    'Impacts and Whooshes': [
        ('Massive drum', sx + 'cinematic-hits/cinematic-drum-massive'), ('Big drum', sx + 'cinematic-hits/cinematic-drum-big'),
        ('Massive slam', sx + 'cinematic-hits/cinematic-slam-massive'), ('Big slam', sx + 'cinematic-hits/cinematic-slam-big'),
        ('Massive metal hit', sx + 'cinematic-hits/cinematic-metal-massive'), ('Big metal hit', sx + 'cinematic-hits/cinematic-metal-big'),
        ('Boom', sx + 'booms-and-bass/boom-hit-strong'), ('Boom and drop', sx + 'booms-and-bass/boom-drop-strong'),
        ('Sub drop', sx + 'booms-and-bass/bass-sub-drop-long'), ('Rumble', sx + 'booms-and-bass/bass-rumble-long'),
        ('Braam', sk + 'cinematic-braam'), ('Aggressive braam', sk + 'aggressive-braam'),
        ('Distant boom', sk + 'distant-bass-boom'), ('Impact with whoosh', sk + 'explosive-impact-whoosh'),
        ('Explosion', lv + '25-CC0-bang-sfx/bang_06'), ('Cannon', lv + '25-CC0-bang-sfx/cannon_02'),
        ('Gunshot', lv + '25-CC0-bang-sfx/shot_01'), ('Glass breaking', lv + '75-cc0-breaking-falling-hit-sfx/bfh1_glass_breaking_03'),
        ('Wood breaking', lv + '75-cc0-breaking-falling-hit-sfx/bfh1_breaking_01'), ('Hammer on metal', sk + 'metal-hammer-hit-1'),
        ('Punch', sk + 'punch-swish'), ('Deep hit', sx + 'impacts/impact-deep-hard'),
        ('Riser, 4 seconds', sx + 'risers-and-fallers/riser-4s-strong'), ('Riser, 2 seconds', sx + 'risers-and-fallers/riser-2s-strong'),
        ('Faller, 4 seconds', sx + 'risers-and-fallers/faller-4s-strong'), ('String riser', sk + 'cinematic-strings-riser'),
        ('Tension riser', sk + 'orchestral-tension-riser'), ('Slow whoosh', sx + 'whooshes/whoosh-slow-hard'),
        ('Fast whoosh', sx + 'whooshes/whoosh-fast-hard'), ('Big whoosh', sk + 'big-whoosh-swipe'),
        ('Trailer whoosh', sk + 'sliding-trailer-whoosh'), ('Reverse whoosh', sx + 'reverse-whooshes/reverse-whoosh-long-strong'),
        ('Magic sparkle', sk + 'magical-sparkle-shimmer'), ('Fairy dust', sk + 'fairy-dust-shimmer'),
        ('Magic burst', sk + 'magic-shimmer-burst'), ('Poof', sk + 'magical-appearance-poof'),
    ],
    'Sci-Fi and Arcade': [
        ('Laser', KD + 'laser1'), ('Laser 2', KD + 'laser4'), ('Laser 3', KD + 'laser7'), ('Big laser', KS + 'laserLarge_000'),
        ('Retro laser', KS + 'laserRetro_000'), ('Zap', KD + 'zap1'), ('Zap, three tones up', KD + 'zapThreeToneUp'),
        ('Zap, three tones down', KD + 'zapThreeToneDown'), ('Phaser up', KD + 'phaserUp1'), ('Phaser down', KD + 'phaserDown1'),
        ('Power up', KD + 'powerUp1'), ('Power up 2', KD + 'powerUp5'), ('Power up 3', KD + 'powerUp9'),
        ('Jump', KD + 'phaseJump1'), ('Coin', RS + 'retro_coin_01'), ('Lose a life', RS + 'retro_die_01'),
        ('Retro explosion', RS + 'retro_explosion_01'), ('Space explosion', KS + 'explosionCrunch_003'),
        ('Low explosion', KS + 'lowFrequency_explosion_000'), ('Force field', KS + 'forceField_000'),
        ('Door opens', KS + 'doorOpen_000'), ('Door closes', KS + 'doorClose_000'), ('Computer', KS + 'computerNoise_000'),
        ('Space engine', KS + 'spaceEngine_000'), ('Thruster', KS + 'thrusterFire_000'), ('Teleport', sk + 'teleport-shimmer'),
        ('Power down', sk + 'power-down-sweep'), ('System power up', sx + 'digital/digital-power-up'),
        ('Scan', sx + 'digital/digital-scan-clear'), ('Hacking', sx + 'digital/digital-hacker'),
        ('Access denied', sx + 'digital/digital-denied'), ('Radio', sx + 'digital/digital-radio'),
        ('Static', sk + 'radio-static-transition'), ('Glitch', sk + 'vhs-glitch'),
        ('Voice: Ready', KV + 'ready'), ('Voice: Go', KV + 'go'), ('Voice: You win', KV + 'you_win'),
        ('Voice: You lose', KV + 'you_lose'), ('Voice: Game over', KV + 'game_over'), ('Voice: Congratulations', KV + 'congratulations'),
    ],
    'Everyday': [
        ('Doorbell', sx + 'everyday-props/props-doorbell'), ('Shop bell', sx + 'everyday-props/props-shop-bell'),
        ('Door creak', C1 + 'door_01'), ('Door closes', C1 + 'door_close_01'), ('Door slam', C1 + 'slam_01'),
        ('Keys', lv + '100-CC0-wood-metal-SFX/keys_01'), ('Lock', lv + '100-CC0-wood-metal-SFX/lock_open_01'),
        ('Old phone ringing', sx + 'phone/phone-ring-classic'), ('Mobile phone ringing', sx + 'phone/phone-ring-modern'),
        ('Phone buzzing', sx + 'phone/phone-vibrate-table'), ('Phone keypad', sx + 'phone/phone-keypad'),
        ('Alarm clock', sx + 'time/time-alarm'), ('Clock ticking', sx + 'time/time-clock'), ('Stopwatch', sx + 'time/time-stopwatch'),
        ('Bell', C1 + 'bell_01'), ('Gong', C1 + 'gong_01'), ('Microwave ding', sk + 'microwave-ding'),
        ('Typewriter ding', sk + 'typewriter-ding'), ('Typing', sx + 'keyboard/keyboard-typing-steady-long'),
        ('Cash register', sx + 'money/money-register'), ('Coins', sx + 'money/money-coins-pour'), ('Coin drop', sx + 'money/money-coin-drop'),
        ('Camera', sk + 'camera-shutter-snap'), ('Camera with flash', sk + 'camera-shutter-flash'),
        ('Light switch', sk + 'light-switch-click'), ('Page turn', sk + 'book-page-flip'), ('Paper tear', sk + 'paper-rip'),
        ('Paper crumple', sk + 'paper-crumple'), ('Zip', sx + 'everyday-props/props-zip'), ('Splash', sx + 'everyday-props/props-splash'),
        ('Drip', sx + 'everyday-props/props-drip'), ('Dishes', C1 + 'dishes_01'), ('Glass clink', C1 + 'glass_01'),
        ('Footsteps on wood', C2 + 'footstep_wood_01'), ('Cat', lv + 'Micro Pack - Cat Meows/Cat Meows - Food Time 1'),
        ('Dog', lv + '80-CC0-creature-SFX/barking_01'),
    ],
    # From Freesound, each one CC0 (FREESOUND below says whose): fs(number of the sound)
    'Crowds': [
        ('Stadium crowd', fs(829455)), ('Roaring crowd', fs(130568)), ('Football stadium', fs(424354)), ('Goal', fs(528799)),
        ('Baseball crowd, home run', fs(691975)), ('Arena cheer', fs(629884)), ('Crowd cheer', fs(397434)), ('Crowd cheer 2', fs(397435)),
        ('Concert crowd cheering', fs(645337)), ('Encore', fs(455660)), ('Applause and whistles', fs(455659)), ('Standing ovation', fs(719376)),
        ('Booing', fs(324893)), ('Boos and hisses', fs(678538)), ('Oohs and aahs', fs(264499)), ('Crowd winces', fs(324897)),
        ('Crowd gasps', fs(439258)), ('Audience laughter', fs(581528)), ('Sitcom laughter', fs(383207)), ('Before the concert', fs(471062)),
        ('Crowd talking', fs(867051)), ('Crowd chanting "more"', fs(702933)),
    ],
    'Vehicles': [
        ('Engine idling', MM + 'Vehicles/wav/Engine1Loop'), ('Engine idling 2', MM + 'Vehicles/wav/Engine2Loop'),
        ('Engine starts', PV + 'engine-start-1'), ('Engine starts 2', PV + 'engine-start-2'),
        ('Engine rev', MM + 'Vehicles/wav/Rev1'), ('Engine rev 2', MM + 'Vehicles/wav/Rev3'), ('Engine rev 3', MM + 'Vehicles/wav/Rev4'), ('Engine rev 4', PV + 'engine-rev-1'),
        ('Car horn', PV + 'car-horn-1'), ('Car horn 2', PV + 'car-horn-2'), ('Car horn 3', PV + 'car-horn-3'),
        ('Skid', MM + 'Vehicles/wav/Skid2'), ('Skid 2', MM + 'Vehicles/wav/Skid3'), ('Skid 3', MM + 'Vehicles/wav/Skid7'), ('Tyre screech', PV + 'tire-screech-1'),
        ('Car crash', PV + 'car-crash-1'), ('Car crash 2', PV + 'car-crash-2'), ('Boost', PV + 'boost-1'), ('Race lights', PV + 'race-light-1'),
        ('Helicopter', MM + 'Vehicles/wav/HelicopterLoop1'), ('Helicopter 2', MM + 'Vehicles/wav/HelicopterLoop3'),
        ('Train', MM + 'Vehicles/wav/TrainLoop1'), ('Train 2', MM + 'Vehicles/wav/TrainLoop4'), ('Train whistle', MM + 'Vehicles/wav/TrainWhistle1'),
    ],
    'Animals and Outdoors': [
        ('Bird', PN + 'bird-chirp-1'), ('Bird 2', PN + 'bird-chirp-2'), ('Bird 3', PN + 'bird-chirp-3'), ('Bird 4', PN + 'bird-chirp-4'),
        ('Frog', PN + 'frog-croak-1'), ('Frog 2', PN + 'frog-croak-2'), ('Bee', PC + 'bee-buzz-1'), ('Bat', PC + 'bat-flap-1'),
        ('Cat meow', CM + 'Trevor'), ('Kitten', CM + 'Tiny Tito'), ('Hungry cat', CM + 'Food Time 1'), ('Hungry cat 2', CM + 'Food Time 5'),
        ('Cats at feeding time', CM + 'Feeding Frenzy'), ('Dog bark', PC + 'dog-bark-1'), ('Dog bark 2', PC + 'dog-bark-2'),
        ('Howl', lv + '80-CC0-creature-SFX/howl'), ('Growl', PC + 'growl-small-1'), ('Roar', PC + 'roar-1'), ('Roar 2', lv + '80-CC0-creature-SFX/roar_01'),
        ('Ocean wave', PN + 'ocean-wave-1'), ('Ocean wave 2', PN + 'ocean-wave-2'), ('Dive into water', PN + 'dive-splash-1'), ('Stone in water', PN + 'stone-drop-1'),
        ('Leaves', PN + 'leaf-rustle-1'), ('Shower of rain', PN + 'rain-burst-1'), ('Steady rain', PN + 'rain-loop-1'), ('Steady wind', PN + 'wind-loop-1'),
        ('Thunder crack', PN + 'thunder-crack-1'), ('Far thunder', PN + 'thunder-far-1'),
        ('Axe', PF + 'axe-chop-1'), ('Tree falls', PF + 'tree-fall-1'), ('Digging', PF + 'dig-1'), ('Pickaxe', PF + 'pickaxe-mine-1'),
        ('Watering can', PF + 'watering-can-1'), ('Fishing cast', PF + 'fishing-cast-1'), ('Fish bites', PF + 'fish-bite-1'),
    ],
    'Explosions and Battle': [
        ('Explosion', MM + 'Explosions/wav/Explosion1'), ('Explosion 2', MM + 'Explosions/wav/Explosion2'), ('Explosion 3', MM + 'Explosions/wav/Explosion4'),
        ('Explosion 4', MM + 'Explosions/wav/Explosion6'), ('Long explosion', MM + 'Explosions/wav/Explosion7'), ('Explosion 5', MM + 'Explosions/wav/Explosion21'),
        ('Explosion 6', MM + 'Explosions/wav/Explosion23'), ('Big explosion', PX + 'explosion-big-1'), ('Big explosion 2', PX + 'explosion-big-2'),
        ('Far explosion', PX + 'explosion-distant-1'), ('Small explosion', PX + 'explosion-small-1'), ('Shockwave', PX + 'shockwave-1'),
        ('Implosion', PX + 'implosion-1'), ('Debris', PX + 'debris-1'), ('Fuse', PX + 'bomb-fuse-1'), ('Firework', PX + 'firework-1'),
        ('Bomb', MM + 'Guns/wav/Bomb1'), ('Bomb 2', MM + 'Guns/wav/Bomb3'), ('Grenade', WF + 'weapons/gren_strong_explosion1'),
        ('Gunshot', MM + 'Guns/wav/Gun1'), ('Gunshot 2', MM + 'Guns/wav/Gun5'), ('Gunshot 3', MM + 'Guns/wav/Gun10'), ('Gunshot 4', MM + 'Guns/wav/Gun15'),
        ('Gunshot 5', MM + 'Guns/wav/Gun20'), ('Reload', MM + 'Guns/wav/Reload1'), ('Machine gun', WF + 'weapons/machinegun_fire'),
        ('Shotgun', WF + 'weapons/riotgun_fire_strong'), ('Ricochet', WF + 'weapons/ric1'), ('Ricochet 2', WF + 'weapons/ric2'),
        ('Rocket fired', WF + 'weapons/rocket_fire_strong'), ('Rocket flying', WF + 'weapons/rocket_fly_strong'), ('Rocket hits', WF + 'weapons/rocket_strong_explosion'),
        ('Blade', WF + 'weapons/blade_strike1'), ('Blade hits wall', WF + 'weapons/blade_hitwall1'),
        ('"Fire in the hole"', KF + 'war_fire_in_the_hole'), ('"Get down"', KF + 'war_get_down'), ('"Go, go, go"', KF + 'war_go_go_go'), ('"Medic"', KF + 'war_medic'),
    ],
    'Announcer': [
        ('"Three"', KA + '3'), ('"Two"', KA + '2'), ('"One"', KA + '1'), ('"Ready"', KA + 'ready'), ('"Begin"', KA + 'begin'), ('"Fight"', KA + 'fight'),
        ('"Round one"', KA + 'round_1'), ('"Round two"', KA + 'round_2'), ('"Round three"', KA + 'round_3'), ('"Final round"', KA + 'final_round'),
        ('"Prepare yourself"', KA + 'prepare_yourself'), ('"Choose your character"', KA + 'choose_your_character'),
        ('"Player one"', KA + 'player_1'), ('"Player two"', KA + 'player_2'), ('"Combo"', KA + 'combo'), ('"Time"', KA + 'time'),
        ('"Sudden death"', KA + 'sudden_death'), ('"Tie breaker"', KA + 'tie_breaker'), ("\"It's a tie\"", KA + "it's_a_tie"),
        ('"Winner"', KA + 'winner'), ('"Loser"', KA + 'loser'), ('"You win"', KA + 'you_win'), ('"You lose"', KA + 'you_lose'),
        ('"Flawless victory"', KA + 'flawless_victory'), ('"Game over"', KA + 'game_over'),
        ('Woman: "Ready"', KF + 'ready'), ('Woman: "Set"', KF + 'set'), ('Woman: "Go"', KF + 'go'), ('Woman: "Hurry up"', KF + 'hurry_up'),
        ('Woman: "Correct"', KF + 'correct'), ('Woman: "Wrong"', KF + 'wrong'), ('Woman: "Congratulations"', KF + 'congratulations'),
        ('Woman: "Level up"', KF + 'level_up'), ('Woman: "New high score"', KF + 'new_highscore'), ('Woman: "Time over"', KF + 'time_over'),
        ('Woman: "Game over"', KF + 'game_over'),
    ],
    'Horror': [
        ('Dread', PH + 'dread-drone-1'), ('Dread 2', PH + 'dread-drone-2'), ('Dread 3', PH + 'dread-drone-3'),
        ('Horror sting', PH + 'horror-sting-1'), ('Horror sting 2', PH + 'horror-sting-2'), ('Horror sting 3', PH + 'horror-sting-3'),
        ('Jump scare', PH + 'jumpscare-1'), ('Jump scare 2', PH + 'jumpscare-2'), ('Jump scare 3', PH + 'jumpscare-3'),
        ('Music box', PH + 'music-box-1'), ('Music box 2', PH + 'music-box-2'), ('Music box 3', PH + 'music-box-3'),
        ('Whisper', PH + 'whisper-1'), ('Whisper 2', PH + 'whisper-2'), ('Whisper 3', PH + 'whisper-3'),
        ('Chains', PH + 'chains-rattle-1'), ('Chains 2', PH + 'chains-rattle-2'), ('Static', PH + 'static-burst-1'), ('Static 2', PH + 'static-burst-2'),
        ('Ghost', PC + 'ghost-moan-1'), ('Ghost 2', PC + 'ghost-moan-2'), ('Zombie', PC + 'zombie-groan-1'), ('Zombie 2', PC + 'zombie-groan-2'),
        ('Monster', lv + '80-CC0-creature-SFX/monster_01'), ('Monster 2', lv + '80-CC0-creature-SFX/monster_04'), ('Troll', lv + '80-CC0-creature-SFX/troll_01'),
        ('Scream', lv + '80-CC0-creature-SFX/scream_01'), ('Scream 2', lv + '80-CC0-creature-SFX/scream_02'),
        ('Heavy door', 'plinkfx/mechanic/door-heavy-1'), ('Creaking door opens', 'plinkfx/mechanic/door-open-1'),
    ],
    'Jingles': [
        ('Victory', PJ + 'victory-1'), ('Level complete', PJ + 'level-complete-1'), ('Achievement', PJ + 'achievement-1'), ('High score', PJ + 'highscore-1'),
        ('Puzzle solved', PJ + 'puzzle-solved-1'), ('Secret found', PJ + 'secret-found-1'), ('Checkpoint', PJ + 'checkpoint-1'), ('Round start', PJ + 'round-start-1'),
        ('Boss intro', PJ + 'boss-intro-1'), ('Lose', PJ + 'lose-1'), ('Game over jingle', PJ + 'game-over-1'),
        *[('Sax jingle %d' % (n + 1), KJ + 'Sax jingles/jingles_SAX%02d' % i) for n, i in enumerate((0, 3, 6, 9, 12))],
        *[('Pizzicato jingle %d' % (n + 1), KJ + 'Pizzicato jingles/jingles_PIZZI%02d' % i) for n, i in enumerate((0, 3, 6, 9, 12))],
        *[('Steel drum jingle %d' % (n + 1), KJ + 'Steel jingles/jingles_STEEL%02d' % i) for n, i in enumerate((0, 3, 6, 9, 12))],
        *[('8-bit jingle %d' % (n + 1), KJ + '8-Bit jingles/jingles_NES%02d' % i) for n, i in enumerate((0, 3, 6, 9, 12))],
        *[('Hit jingle %d' % (n + 1), KJ + 'Hit jingles/jingles_HIT%02d' % i) for n, i in enumerate((0, 3, 6, 9, 12))],
    ],
    'Footsteps and Games': [
        *[('Step on ' + w, 'plinkfx/footstep/step-%s-1' % f) for w, f in (('wood', 'wood'), ('stone', 'stone'), ('gravel', 'gravel'), ('grass', 'grass'),
            ('sand', 'sand'), ('snow', 'snow'), ('mud', 'mud'), ('carpet', 'carpet'), ('metal', 'metal'), ('water', 'water'))],
        ('Heavy step', 'plinkfx/footstep/step-heavy-1'),
        ('Cards shuffled', KC + 'cardShuffle'), ('Cards fanned', KC + 'cardFan1'), ('Card placed', KC + 'cardPlace1'), ('Card slid', KC + 'cardSlide1'),
        ('Card shoved', KC + 'cardShove1'), ('Pack of cards opened', KC + 'cardOpenPackage1'), ('Chip laid', KC + 'chipLay1'), ('Chips collide', KC + 'chipsCollide1'),
        ('Chips handled', KC + 'chipsHandle1'), ('Chips stacked', KC + 'chipsStack1'), ('Dice thrown', KC + 'diceThrow1'), ('Die thrown', KC + 'dieThrow1'),
        ('Dice shaken', KC + 'dieShuffle1'),
        ('Door opens', 'plinkfx/mechanic/door-open-2'), ('Door closes', 'plinkfx/mechanic/door-close-1'), ('Chest opens', 'plinkfx/mechanic/chest-open-1'),
        ('Lever', 'plinkfx/mechanic/lever-1'), ('Lock opens', 'plinkfx/mechanic/lock-open-1'), ('Locked', 'plinkfx/mechanic/locked-1'),
        ('Ratchet', 'plinkfx/mechanic/ratchet-1'), ('Machine', 'plinkfx/mechanic/machine-1'), ('Button', 'plinkfx/mechanic/button-1'),
        ('Crate breaks', 'plinkfx/world/crate-break-1'), ('Pot breaks', 'plinkfx/world/pot-break-1'), ('Rocks crumble', 'plinkfx/world/rock-crumble-1'),
    ],
}
# What goes round while its key is held: the ambiences (not the claps of thunder), the crowds, the engines, the ticking
HOLD = ({label for label, _ in KITS['Weather and Ambience'] if 'hunder' not in label}
        | {label for label, _ in KITS['Crowds']}
        | {'Computer', 'Space engine', 'Thruster', 'Clock ticking', 'Engine idling', 'Engine idling 2', 'Helicopter', 'Helicopter 2',
           'Train', 'Train 2', 'Steady rain', 'Steady wind', 'Dread', 'Dread 2', 'Dread 3'})
