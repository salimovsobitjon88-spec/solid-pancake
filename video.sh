#!/bin/bash
# kadrlar + subtitr + ovoz (bo'lsa: ovoz.mp3) -> multfilm.mp4
set -e
python3 subs.py
V=(); [ -s subs.srt ] && V=(-vf "subtitles=subs.srt:force_style='FontName=Noto Sans,Bold=1,FontSize=17,Outline=2,MarginV=22'")
S=(); [ -f ovoz.mp3 ] && S=(-i ovoz.mp3 -c:a aac -b:a 160k -shortest)
ffmpeg -v error -y -framerate "$(cat frames/fps.txt)" -i frames/%05d.png "${S[@]}" "${V[@]}" -c:v libx264 -crf 17 -pix_fmt yuv420p -movflags +faststart multfilm.mp4
