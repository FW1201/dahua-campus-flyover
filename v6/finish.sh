#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
python titles.py
ffmpeg -nostdin -y -v error -stats -i dahua-v6-4K-clean.mp4 \
 -loop 1 -t 6.58 -framerate 24 -i work/title.png \
 -f concat -safe 0 -i work/plates/timing.txt -i ../v5/music/dahua-school-song.mp3 \
 -filter_complex "[1:v]format=rgba,fade=t=out:st=5.75:d=0.75:alpha=1[title];[0:v][title]overlay=eof_action=pass:enable='lt(t,6.5)'[base];[base][2:v]overlay=0:H-h:eof_action=pass,format=nv12[mix];[3:a]atrim=duration=94,asetpts=PTS-STARTPTS,volume=2.5dB,afade=t=out:st=93.65:d=0.35[song]" \
 -map '[mix]' -map '[song]' -c:v h264_videotoolbox -b:v 64M -profile:v high -g 48 -colorspace bt709 -color_trc bt709 -color_primaries bt709 -c:a aac -b:a 256k -ar 44100 -ac 2 -t 94 -movflags +faststart work/film.mp4
test "$(ffprobe -v error -select_streams v:0 -show_entries stream=nb_frames -of csv=p=0 work/film.mp4)" = 2256
mv work/film.mp4 dahua-v6-4K-school-song.mp4
