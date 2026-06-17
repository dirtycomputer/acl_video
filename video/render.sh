#!/usr/bin/env bash
#
# Render all TIKE scenes and concatenate them into a single video.
#
# Usage:
#   ./render.sh            # high quality 1080p30 (default)
#   ./render.sh -ql        # quick low-quality preview
#
# Requires the project virtualenv at ../.venv with manim + manim-voiceover.
set -euo pipefail

cd "$(dirname "$0")"
QFLAG="${1:--qh}"          # -qh = 1080p, override fps to 30 below
FPS=30

SCENES=(
  S01_Title
  S02_Why
  S03_Problem
  S04_Estimators
  S05_Zipf
  S06_IS
  S07_Method
  S07b_Framework
  S08_Theory
  S09_Experiments
  S10_Conclusion
)

# Resolution dir used by manim for -qh is 1080p<fps>; for -ql it is 480p15.
case "$QFLAG" in
  -qh) RESDIR="1080p${FPS}" ;;
  -qm) RESDIR="720p${FPS}" ;;
  -ql) RESDIR="480p15"; FPS=15 ;;
  *)   RESDIR="1080p${FPS}" ;;
esac

echo ">> Rendering ${#SCENES[@]} scenes at ${QFLAG} (${FPS} fps)"
for s in "${SCENES[@]}"; do
  echo ">> $s"
  manim "$QFLAG" --fps "$FPS" tike_video.py "$s"
done

# Build the concat list in scene order.
LIST=concat_list.txt
: > "$LIST"
for s in "${SCENES[@]}"; do
  echo "file 'media/videos/tike_video/${RESDIR}/${s}.mp4'" >> "$LIST"
done

OUT=TIKE_explained.mp4
echo ">> Concatenating into $OUT"
# Re-encode on concat so all segments share identical stream params.
ffmpeg -y -f concat -safe 0 -i "$LIST" \
  -c:v libx264 -pix_fmt yuv420p -crf 20 -preset medium \
  -c:a aac -b:a 192k "$OUT"

echo ">> Done: $(pwd)/$OUT"
ffprobe -v error -show_entries format=duration -of default=nk=1:nw=1 "$OUT" \
  | awk '{printf ">> Duration: %d min %d sec\n", $1/60, $1%60}'
