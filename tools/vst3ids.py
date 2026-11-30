#!/usr/bin/env python3
"""Prints the audio classes in a Linux VST3 bundle, one per line, as
"<id> <name>", where <id> is how StageRig names the plugin on every computer:
"vst3:" and JUCE's uniqueId in hex (the class id read as four big-endian
32-bit words, hashed value * 31 + word).

    tools/vst3ids.py "/path/Plugin.vst3"

It loads the plugin's library and asks its factory, so run it as its own
process (build-plugins.py does): a plugin that misbehaves on load takes only
this process with it."""

import ctypes, glob, os, sys

class PClassInfo(ctypes.Structure):
    _fields_ = [('cid', ctypes.c_ubyte * 16), ('cardinality', ctypes.c_int32),
                ('category', ctypes.c_char * 32), ('name', ctypes.c_char * 64)]


def juce_unique_id(cid):
    value = 0
    for i in range(0, 16, 4):
        word = (cid[i] << 24) | (cid[i + 1] << 16) | (cid[i + 2] << 8) | cid[i + 3]
        value = (value * 31 + word) & 0xFFFFFFFF
    return '%x' % value


def classes(bundle):
    so = glob.glob(os.path.join(bundle, 'Contents', 'x86_64-linux', '*.so'))
    if not so:
        sys.exit('no x86_64-linux library in ' + bundle)
    lib = ctypes.CDLL(so[0], mode=ctypes.RTLD_LOCAL)
    entry = getattr(lib, 'ModuleEntry', None)
    if entry is not None:
        entry.restype, entry.argtypes = ctypes.c_bool, [ctypes.c_void_p]
        entry(lib._handle)
    get = lib.GetPluginFactory
    get.restype = ctypes.c_void_p
    factory = get()
    vtable = ctypes.cast(ctypes.cast(factory, ctypes.POINTER(ctypes.c_void_p))[0], ctypes.POINTER(ctypes.c_void_p))
    count = ctypes.CFUNCTYPE(ctypes.c_int32, ctypes.c_void_p)(vtable[4])
    info_of = ctypes.CFUNCTYPE(ctypes.c_int32, ctypes.c_void_p, ctypes.c_int32, ctypes.POINTER(PClassInfo))(vtable[5])
    for i in range(count(factory)):
        info = PClassInfo()
        if info_of(factory, i, ctypes.byref(info)) == 0 and info.category == b'Audio Module Class':
            yield 'vst3:' + juce_unique_id(bytes(info.cid)), info.name.decode('utf-8', 'replace')


if __name__ == '__main__':
    for uid, name in classes(sys.argv[1]):
        print(uid, name)
    sys.stdout.flush()
    os._exit(0)   # no library teardown: some plugins crash on unload
