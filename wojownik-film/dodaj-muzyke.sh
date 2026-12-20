#!/bin/sh
# Użycie: ./wojownik-film/dodaj-muzyke.sh /ścieżka/do/dark-fantasy-ambient-dungeon-synth-248213.mp3
# Źródło i warunki: docs/wojownik-brama-wspomnien-muzyka.html. Pliku muzyki nie redystrybuujemy osobno.
set -eu
[ "$#" = 1 ] || { echo 'Podaj ścieżkę do pobranego pliku MP3.' >&2; exit 1; }
FF=${FFMPEG:-ffmpeg}
"$FF" -y -i docs/wojownik-brama-wspomnien.mp4 -i "$1" -filter_complex '[0:a]asplit=2[base][control];[1:a]atrim=duration=54,asetpts=PTS-STARTPTS,volume=0.25,afade=t=in:st=0:d=2,afade=t=out:st=51:d=3[music];[music][control]sidechaincompress=threshold=0.035:ratio=5:attack=150:release=900[ducked];[base][ducked]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.9:level=false,volume=0.95[mix]' -map 0:v -map '[mix]' -t 54 -c:v copy -c:a aac -b:a 192k -movflags +faststart docs/wojownik-brama-wspomnien-muzyka.mp4
