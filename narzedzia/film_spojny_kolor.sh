#!/usr/bin/env bash
# Subtelne wykończenie zmontowanego filmu. Dźwięk pozostaje bez zmian.
set -euo pipefail
FFMPEG="${FFMPEG:-ffmpeg}"
"$FFMPEG" -y -i film-final/echoes-of-the-abyss-muzyka.mp4 \
  -filter_complex "[0:v]split[sharp][soft];[soft]gblur=sigma=12[blur];[sharp][blur]blend=all_expr='A*0.94+B*0.06',eq=contrast=1.02:brightness=0.004:saturation=0.96,vignette=angle=PI/10,format=yuv420p[v]" \
  -map '[v]' -map 0:a:0 -c:v libx264 -preset medium -crf 18 -c:a copy \
  -movflags +faststart film-final/echoes-of-the-abyss-filmowy.mp4
