#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p work
work/render 3840 4 1 2256 | ffmpeg -nostdin -y -loglevel error -f rawvideo -pix_fmt bgra -s 3840x2160 -framerate 24 -i pipe:0 \
  -vf 'scale=out_color_matrix=bt709:out_range=tv,format=nv12' -an -c:v h264_videotoolbox -b:v 78M -g 48 -profile:v high -colorspace bt709 -color_primaries bt709 -color_trc bt709 -movflags +faststart work/master.mp4
test "$(ffprobe -v error -select_streams v:0 -show_entries stream=nb_frames -of csv=p=0 work/master.mp4)" = 2256
mv work/master.mp4 dahua-v7-4K-clean.mp4
