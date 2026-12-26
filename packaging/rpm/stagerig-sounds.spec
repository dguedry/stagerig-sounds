# Built by packaging/build.sh, which sets version_.
Name:           stagerig-sounds
Version:        %{version_}
Release:        1
Summary:        Free sampled instruments and ready sounds for StageRig
License:        GPL-3.0-or-later
URL:            https://github.com/dguedry/stagerig-sounds
BuildArch:      noarch
Source0:        stagerig-sounds
Source1:        SHA256SUMS
Source2:        README
Source3:        LICENSE
Requires:       stagerig
Requires:       (curl or wget)
Requires:       unzip
# For the plugins in StageRig Plugins, which it downloads
Requires:       libsndfile
Requires:       cairo
# Calf's editor windows
Recommends:     gtk2

%description
86 free sampled instruments in eight packs -- pianos, electric pianos, band,
drums, orchestra and choir, organs and mallets, world and percussion, sound effects -- and
88 ready sounds made from them, each a finished program with a reverb, set
to one loudness. Installing this package downloads the packs (about 5.6 GB) into
/usr/share/stagerig/instruments and checks each one; removing it removes
them. It also downloads StageRig Plugins (about 0.6 GB, on 64-bit PCs):
28 free synths and effects -- Surge XT, Dexed, OB-Xf, Odin 2, setBfree,
Dragonfly Reverb and more -- into /usr/lib/stagerig, the same on every
Linux, whatever its own repositories carry.

%install
install -Dm755 %{SOURCE0} %{buildroot}%{_bindir}/stagerig-sounds
install -Dm644 %{SOURCE1} %{buildroot}%{_datadir}/stagerig-sounds/SHA256SUMS
install -Dm644 %{SOURCE2} %{buildroot}%{_docdir}/stagerig-sounds/README
install -Dm644 %{SOURCE3} %{buildroot}%{_licensedir}/stagerig-sounds/LICENSE

%files
%{_licensedir}/stagerig-sounds/
%{_docdir}/stagerig-sounds/
%{_bindir}/stagerig-sounds
%{_datadir}/stagerig-sounds/

%post
# A download that stops does not fail the install; it says how to retry.
if ! %{_bindir}/stagerig-sounds; then
    echo ""
    echo "StageRig Sounds: the packs did not all download. When you are online, run:"
    echo "    sudo stagerig-sounds"
fi
exit 0

%preun
if [ "$1" -eq 0 ]; then %{_bindir}/stagerig-sounds --remove || :; fi
