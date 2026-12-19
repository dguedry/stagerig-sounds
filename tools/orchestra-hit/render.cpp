#include <sfizz.hpp>
#include <cstdio>
#include <cstdlib>
#include <vector>
// rend file.sfz out.f32 lo hi vel holdSec totalSec : each key, mono float at 48k, back to back
int main(int c,char**a){ int lo=atoi(a[3]),hi=atoi(a[4]),vel=atoi(a[5]); double hold=atof(a[6]),tot=atof(a[7]);
 sfz::Sfizz s; s.setSampleRate(48000); s.setSamplesPerBlock(256); s.enableFreeWheeling(); if(!s.loadSfzFile(a[1]))return 1; s.setVolume(0);
 FILE*f=fopen(a[2],"wb"); std::vector<float>l(256),r(256);
 for(int k=lo;k<=hi;++k){ int nb=tot*48000/256,off=hold*48000/256; s.noteOn(0,k,vel);
  for(int b=0;b<nb;++b){ if(b==off)s.noteOff(0,k,0); float*o[2]={l.data(),r.data()}; s.renderBlock(o,256,1); for(int i=0;i<256;++i){float m[2]={l[i],r[i]};fwrite(m,4,2,f);} }
  s.allSoundOff(); float*o[2]={l.data(),r.data()}; for(int b=0;b<8;++b)s.renderBlock(o,256,1);} fclose(f);}
