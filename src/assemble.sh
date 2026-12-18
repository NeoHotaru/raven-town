#!/bin/bash
ROOT="${RAVEN_ROOT:-$(cd "$(dirname "$0")/.." && pwd)}"
# assemble.sh "01 02 …" : frames (hard-linked into one numbered sequence) + subtitles + mix -> out/Raven_Town.mp4. env OUT, CRF
cd "$ROOT"; FF="${FFMPEG_BIN:-ffmpeg}"; SH=${1:-01 02 03 04 05 06 07 08 09 10 11}; mkdir -p out; rm -rf frames/_seq; mkdir -p frames/_seq; n=0
for s in $SH; do for f in frames/S$s/*.png; do n=$((n+1)); ln "$f" frames/_seq/$(printf %05d $n).png; done; done; echo "frames $n"
V="scale=out_color_matrix=bt709:out_range=tv,format=yuv420p"; TAG="-colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv"
# grain is kept with a low crf and the grain tune
$FF -v error -y -framerate 24 -i frames/_seq/%05d.png -i audio/mix/mix.wav -vf "ass=audio/raven_town.ass:fontsdir=assets/fonts,$V" -map 0:v -map 1:a -c:v libx264 -preset slow -crf ${CRF:-15} -maxrate 60M -bufsize 90M -profile:v high -tune grain $TAG -c:a aac -b:a 320k -shortest -movflags +faststart ${OUT:-out/Raven_Town.mp4} 2>&1 | grep -v "memory font"
"${FFPROBE_BIN:-ffprobe}" -v error -show_entries stream=codec_name,width,height,r_frame_rate,nb_frames,duration,bit_rate,pix_fmt -of compact ${OUT:-out/Raven_Town.mp4}; ls -la ${OUT:-out/Raven_Town.mp4}
