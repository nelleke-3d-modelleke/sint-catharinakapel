#!/bin/bash
# alle vaste beelden naar renders/: camera, zon (richting,hoogte), belichting, formaat
cd "$(dirname "$0")"; printf '%s\n' "geheel 340,40 -.05 1400x1050" "voorgevel 80,42 -.05 1100x1400" "transept 330,42 -.05 1400x1050" "koor 270,42 -.05 1400x1050" "lucht 340,42 -.1 1400x1100" "dakruiter 320,40 -.05 1100x1400" |
xargs -P 2 -L 1 sh -c './render.sh --camera $0 --zon $1 --licht=$2 --formaat $3 --samples ${SAMPLES:-72} >/dev/null 2>&1 && echo $0'
