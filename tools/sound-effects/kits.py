"""What is on each key of the Sound Effects kits: (what the player reads, where it is in
free-sfx-library's sounds/ folder, without the file's ending). Keys go up from C2 (36),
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
}
# What goes round while its key is held: the ambiences (not the claps of thunder), the engines, the ticking
HOLD = ({label for label, _ in KITS['Weather and Ambience'] if 'hunder' not in label}
        | {'Computer', 'Space engine', 'Thruster', 'Clock ticking'})
