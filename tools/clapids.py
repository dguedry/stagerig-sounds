#!/usr/bin/env python3
"""Prints the plugins in a Linux CLAP file, one per line, as "clap:<id> <name>":
how StageRig names each on every computer.

    tools/clapids.py "/path/Plugin.clap"

It loads the plugin, so run it as its own process (build-plugins.py does)."""

import ctypes as C, os, sys


class Entry(C.Structure):
    _fields_ = [('version', C.c_uint32 * 3), ('init', C.CFUNCTYPE(C.c_bool, C.c_char_p)),
                ('deinit', C.CFUNCTYPE(None)), ('get_factory', C.CFUNCTYPE(C.c_void_p, C.c_char_p))]


class Descriptor(C.Structure):
    _fields_ = [('version', C.c_uint32 * 3), ('id', C.c_char_p), ('name', C.c_char_p)]


class Factory(C.Structure):
    _fields_ = [('count', C.CFUNCTYPE(C.c_uint32, C.c_void_p)),
                ('descriptor', C.CFUNCTYPE(C.POINTER(Descriptor), C.c_void_p, C.c_uint32))]


if __name__ == '__main__':
    path = os.path.abspath(sys.argv[1])
    entry = Entry.in_dll(C.CDLL(path, mode=C.RTLD_LOCAL), 'clap_entry')
    if not entry.init(path.encode()):
        sys.exit('%s does not start' % path)
    at = entry.get_factory(b'clap.plugin-factory')
    factory = C.cast(at, C.POINTER(Factory)).contents
    for i in range(factory.count(at)):
        d = factory.descriptor(at, i).contents
        print('clap:%s %s' % (d.id.decode(), d.name.decode()))
    sys.stdout.flush()
    os._exit(0)
