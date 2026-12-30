#!/bin/bash
# kadrlar + subtitr + ovoz (bo'lsa: ovoz.mp3) -> multfilm.mp4
set -e
python3 subs.py
# miltillashni kamaytirish (qo'shni kadrlar bilan moslab tozalash); xato bo'lsa asl kadrlar qoladi
if [ -f tinchit.py ] && [ "$(ls frames/*.png | wc -l)" -gt 2 ]; then
  pip install -q numpy opencv-python-headless && python3 tinchit.py frames frames_t 2 && cp frames_t/*.png frames/ || echo "tinchit ishlamadi"
fi
V=(); [ -s subs.srt ] && V=(-vf "subtitles=subs.srt:force_style='FontName=Noto Sans,Bold=1,FontSize=17,Outline=2,MarginV=22'")
S=(); [ -f ovoz.mp3 ] && S=(-i ovoz.mp3 -c:a aac -b:a 160k -shortest)
ffmpeg -v error -y -framerate "$(cat frames/fps.txt)" -i frames/%05d.png "${S[@]}" "${V[@]}" -c:v libx264 -crf 17 -pix_fmt yuv420p -movflags +faststart multfilm.mp4
