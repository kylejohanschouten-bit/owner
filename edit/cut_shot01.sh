#!/bin/bash
# Shot 1 preview cut: graded frames, white-out on the hit (frame 47), hold white, fade out; sound placed on its peaks.
# Hit = frame 47 = 1.533 s. Peaks: swing 0.12 s, impact 0.08 s.
set -e
cd "$(dirname "$0")/.."
A=audio/shot01
mkdir -p out
run() { ffmpeg -v error -y -framerate 30 -i renders/shot01/f_%04d.png \
  -i $A/bed.wav -i $A/swing.wav -i $A/impact.wav \
  -filter_complex "\
[0:v]eq=contrast=1.06:saturation=1.05,vignette=PI/5,noise=alls=4:allf=t,\
fade=out:st=1.50:d=0.07:color=white,tpad=stop_mode=clone:stop_duration=0.5,fade=out:st=2.05:d=0.25:color=black,format=yuv420p10le[v];\
[1:a]volume=-6dB,afade=out:st=2.0:d=0.3[bed];\
[2:a]adelay=1300|1300,volume=-2dB[sw];\
[3:a]adelay=1453|1453[hit];\
[bed][sw][hit]amix=inputs=3:normalize=0,atrim=0:2.3,alimiter=limit=0.89[a]" \
  -map "[v]" -map "[a]" -t 2.3 "$@"; }
# master and phone copy both straight from the frames (never re-encode the master)
run -c:v libx264 -preset slow -crf 13 -tune grain -pix_fmt yuv420p -c:a aac -b:a 256k out/shot01_master.mp4
run -c:v libx265 -preset slow -crf 14 -pix_fmt yuv420p10le -profile:v main10 -tag:v hvc1 -x265-params aq-mode=3 -c:a aac -b:a 256k out/shot01_phone.mp4
ls -l out
