#!/bin/bash
# Kino yakuni (darslar 53254, 53567, 53673): nur yoyilishi, linza rang xatosi (faqat chetda), chet qorayishi, plyonka donasi.
# ./yakun.sh kirish.mp4 chiqish.mp4 [kuch=1]
K=${3:-1}; read W H <<<$(ffprobe -v error -select_streams v:0 -show_entries stream=width,height -of csv=p=0 "$1" | tr ',' ' ')
b=$(awk "BEGIN{print .62*$K}"); c=$(awk "BEGIN{print .0022*$K}"); s=$(awk "BEGIN{print $W/90}"); g=$(awk "BEGIN{printf \"%d\", 4*$K+.5}")
ffmpeg -v error -y -i "$1" -filter_complex "[0:v]format=gbrp,split=2[a][n];\
[n]scale=iw/4:ih/4,colorlevels=rimin=.62:gimin=.62:bimin=.62,gblur=sigma=$s,colorchannelmixer=rr=1:gg=.72:bb=.52,scale=$W:$H:flags=bicubic[nur];\
[a][nur]blend=all_expr='255-(255-A)*(255-B*$b)/255'[q];\
[q]split=3[r0][g0][b0];[r0]lenscorrection=k1=-$c:k2=0:i=bilinear,extractplanes=r[r];[g0]extractplanes=g[gg];[b0]lenscorrection=k1=$c:k2=0:i=bilinear,extractplanes=b[bb];\
[gg][bb][r]mergeplanes=0x001020:gbrp,crop=iw*.992:ih*.992,scale=$W:$H:flags=lanczos,vignette=angle=PI/9:mode=forward,noise=alls=$g:allf=t,format=yuv420p[o]" -map "[o]" -map 0:a? -c:v libx264 -crf 18 -preset medium -maxrate 14M -bufsize 28M -movflags +faststart -c:a copy "$2"
