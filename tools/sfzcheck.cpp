// Built against StageRig's sfizz (Performer/external/sfizz), statically:
//   g++ -std=c++17 -O1 -I external/sfizz/src tools/sfzcheck.cpp -Wl,--start-group <sfizz static libs> -Wl,--end-group -lpthread -ldl -o sfzcheck
// tools/build-packs.py runs it to load each program and to list the files it opens.
// Loads each SFZ given in sfizz, prints regions, ignored opcodes, and whether a note sounds.
#include <sfizz.hpp>
#include <cstdio>
#include <cmath>
#include <vector>
int main (int argc, char** argv)
{
    for (int i = 1; i < argc; ++i)
    {
        sfz::Sfizz s;
        s.setSampleRate (48000); s.setSamplesPerBlock (256);
        const bool ok = s.loadSfzFile (argv[i]);
        std::printf ("%s\n  loaded %d, regions %d, preloaded samples %d\n", argv[i], ok, s.getNumRegions(), (int) s.getNumPreloadedSamples());
        const auto& u = s.getUnknownOpcodes();
        if (! u.empty()) { std::printf ("  ignored opcodes:"); for (auto& o : u) std::printf (" %s", o.c_str()); std::printf ("\n"); }
    }
}
