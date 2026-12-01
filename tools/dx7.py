"""The DX7 cartridges in StageRig Plugins, for Dexed: 32 voices each (a DX7
bulk dump, 4104 bytes), from https://yamahablackboxes.com/collection/yamaha-dx7-synthesizer/patches/.
Yamaha's factory ROMs and VRC voice ROMs, and GreyMatter's E! card soundbank.
build-plugins.py fetches each once into build/dx7-downloads, checks it against
its sha256 here, and puts it in "StageRig Plugins/DX7 cartridges/<folder>/<name>.syx",
where StageRig lists it under Dexed's Presets... and plugin-sounds.py takes voices from it."""

URL = 'https://yamahablackboxes.com/patches/dx7/%s/%s.syx'

# (folder in the pack, group on the site, file on the site, name in the pack, sha256)
CARTRIDGES = [
    ('Yamaha DX7 factory', 'factory', 'rom1a', 'ROM1A Master', '91416e81d0fad931f6c7b5dc5bcfd7b7c48f5340b3753b7d3bf99f439fdd104d'),
    ('Yamaha DX7 factory', 'factory', 'rom1b', 'ROM1B Keyboard and Plucked', '15c817360f56f7bd0e269575291cbfac91a45f0ee6125479abfdc4d69a560b4b'),
    ('Yamaha DX7 factory', 'factory', 'rom2a', 'ROM2A Orchestral and Percussive', '5254f04b674aa872e8f09a8b5828cc5454f79495e4aa5bbba8a3cac3c606a699'),
    ('Yamaha DX7 factory', 'factory', 'rom2b', 'ROM2B Synth, Complex and Effects', '1efb00f24e28df03470ebca19cadd63cb98b5f099b5e7502dd6f232ddb23af54'),
    ('Yamaha DX7 factory', 'factory', 'rom3a', 'ROM3A Master (US)', '157b71a53a9881c8209bb5de57f6d9519d5f43cb7cae591c4606e7fb52ff9d86'),
    ('Yamaha DX7 factory', 'factory', 'rom3b', 'ROM3B Keyboard and Plucked', '0f21e5f28f0b6c77ef5cef839bb244d8946b2ee2243e88e1ba19f46c4aa85e30'),
    ('Yamaha DX7 factory', 'factory', 'rom4a', 'ROM4A Orchestral and Percussive', 'b34f01b5ee8690e5b45351a960eed3dea2fdd72318b419303d23f07d5e411fda'),
    ('Yamaha DX7 factory', 'factory', 'rom4b', 'ROM4B Synth, Complex and Effects', 'd4eae13570569e27894a21593a9c591a474a1b945c13c3a0a933c42dee684c0b'),
    ('Yamaha VRC cartridges', 'vrc', 'vrc101a', 'VRC-101A', '5356b78317ac6a1abf1d3de2ee4afa2e7f4b0f4c1fb92623517d83177ebed355'),
    ('Yamaha VRC cartridges', 'vrc', 'vrc101b', 'VRC-101B', 'c2c3a9bb9d4400b392dc0f191b712587f2d2fb24349c343c86fb29e2c491526f'),
    ('Yamaha VRC cartridges', 'vrc', 'vrc102a', 'VRC-102A', '2d2831b420b2d6f2571d064380f25f0aa98715af5d757a73109477ee358fede9'),
    ('Yamaha VRC cartridges', 'vrc', 'vrc102b', 'VRC-102B', '6beb2d4e2efb2a3fc7d01be5e4ac2eba2a3d757d8eda74366d9077e8b710dd6f'),
    ('Yamaha VRC cartridges', 'vrc', 'vrc103a', 'VRC-103A', '754b76d8eb7e9a72c6844fd6ac377330845e7826f79ddeaae82633edb14b9ed6'),
    ('Yamaha VRC cartridges', 'vrc', 'vrc103b', 'VRC-103B', 'c2425222d5dc509f43a05ae043423f4dbe2176f4af59f5c00b0d76d7dc5141b5'),
    ('Yamaha VRC cartridges', 'vrc', 'vrc104a', 'VRC-104A', '7a5dd7979bb0be2e7678ca2fcde828c098141b3092d31c772df554d7414dab91'),
    ('Yamaha VRC cartridges', 'vrc', 'vrc104b', 'VRC-104B', 'de14ed916d6496c67e1f66521eb02133930d1f66725bbc92ac265d6bacc7fa15'),
    ('Yamaha VRC cartridges', 'vrc', 'vrc105a', 'VRC-105A', '5b6b466cafcf04331227cae9561ae82b7316beb586dcf978adf44efa5aeba2ea'),
    ('Yamaha VRC cartridges', 'vrc', 'vrc105b', 'VRC-105B', '1f423b35be11621aba4f74fe410d5b99b5dcfa0f0d9aac8f9f4e1e8ae5a23986'),
    ('Yamaha VRC cartridges', 'vrc', 'vrc106a', 'VRC-106A', '05f1573592793e974c855db745eafa2ba321d7e6332b74529f6ca36b8be8c093'),
    ('Yamaha VRC cartridges', 'vrc', 'vrc106b', 'VRC-106B', '01cea1b37989ea5772734dbfda76dc9acf9a6e5dc0aaa60ed2971a577d257681'),
    ('Yamaha VRC cartridges', 'vrc', 'vrc107a', 'VRC-107A', '4a4b6b6b5c76dac5f618065d64606d930182d3ef5c004b2edb2f6067d43466a0'),
    ('Yamaha VRC cartridges', 'vrc', 'vrc107b', 'VRC-107B', 'a5a1a37a230abaa581f8a9be467230365c73e11d267ba5be7f476d6d79314ae2'),
    ('Yamaha VRC cartridges', 'vrc', 'vrc108a', 'VRC-108A', 'cbca27b69c04ba6b2ebaedfb9b33f632fd05f83cf0a1efe0058d39243cbe6aca'),
    ('Yamaha VRC cartridges', 'vrc', 'vrc108b', 'VRC-108B', 'e73e181aec5c3a8a121aab5f757408e6bd1f9e7f8fddc41af356636766e20df7'),
    ('Yamaha VRC cartridges', 'vrc', 'vrc109a', 'VRC-109A', 'bb7ab20e105aa5f3457aa4dcba3c288583dca197a5a18f47514a2379b110d140'),
    ('Yamaha VRC cartridges', 'vrc', 'vrc109b', 'VRC-109B', 'a07ddeab3263c2b4743bc654cbe79603b043e357e72bdb354f4aadf98d8506b0'),
    ('Yamaha VRC cartridges', 'vrc', 'vrc110a', 'VRC-110A', '910835e68db2585e95998811c5132c3398ab5d07c6a80a9eb75ee1769cb1e39b'),
    ('Yamaha VRC cartridges', 'vrc', 'vrc110b', 'VRC-110B', '072eb2b832357eeffb57d8c3953085490ef35b32e91b798e495b8b047bdd7fbf'),
    ('Yamaha VRC cartridges', 'vrc', 'vrc111a', 'VRC-111A', '199e101d0e8291de034569a1652aa21b75ce39d8e400481c3d8fadbb8ccfb7dc'),
    ('Yamaha VRC cartridges', 'vrc', 'vrc111b', 'VRC-111B', '0b5433acbd4b9d734d6421a187f96e550b0be45512cde5c59f2d59c9aa363097'),
    ('Yamaha VRC cartridges', 'vrc', 'vrc112a', 'VRC-112A', '62aa54ab3242b4d77d1995c5c15f90081d6c46ef7deadd5b4a9bf47de87fdbce'),
    ('Yamaha VRC cartridges', 'vrc', 'vrc112b', 'VRC-112B', '24c76ac10830faa005a05df31bce351ae29cfe417e694f3c122291a809b9420c'),
    ('GreyMatter E! card', 'greymatter', '2', 'Soundbank disk 2', '22c2510e0bbf184f20e9fabbb29e9ac1476bac653fddd246dc8ccf4480f9fbac'),
    ('GreyMatter E! card', 'greymatter', '5', 'Soundbank disk 5', 'c3d8aee7c22da4356c86961c9b12640e0a28c624bb5d960d010bd3eef0b9c740'),
    ('GreyMatter E! card', 'greymatter', '7', 'Soundbank disk 7', 'c23f053d9b63ad6fbb1cf4bf70ef74088a9506bc9490dbfe9af29cd672bd0e33'),
]
