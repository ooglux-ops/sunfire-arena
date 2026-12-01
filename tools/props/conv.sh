#!/bin/bash
# conv.sh <category-dir> <asset> <ratio> <texsize>
set -e;export PATH=/home/claude/.npm-global/bin:$PATH
d=/home/claude/phm/$1;a=$2;r=${3:-0.5};ts=${4:-512}
cd $d; git checkout -q HEAD -- $a/1k 2>/dev/null || true
cd $a/1k; git lfs pull -I "$a/1k/*" >/dev/null 2>&1 || true
f=$(ls *.gltf|head -1); [ -n "$ALPHA" ] && python3 /home/claude/tools/alphafix.py $f
gltf-transform optimize $f /home/claude/phout/$a.glb --compress meshopt --texture-compress webp --texture-size $ts --instance false --simplify true --simplify-ratio $r --simplify-error 0.01 >/dev/null 2>&1
python3 /home/claude/tools/glb2json.py /home/claude/phout/$a.glb /home/claude/sunfire-arena/assets/ph/$a.json
echo "$a $(du -k /home/claude/sunfire-arena/assets/ph/$a.json|cut -f1)KB"
