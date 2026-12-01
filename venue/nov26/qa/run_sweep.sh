#!/bin/bash
# usage: run_sweep.sh <html...>   -> sweep_results.jsonl ; 5 in parallel (VL-12)
SIZES="320x568 375x667 360x780 390x844 412x915 430x932 667x375 844x390 932x430 768x1024 820x1180 1024x1366 1024x768 1180x820 1000x700 1280x720 1366x768 1440x900 1536x864 1920x1080 1920x1200 2560x1440 3440x1440"
: > sweep_results.jsonl
for f in "$@"; do for s in $SIZES; do echo "$f ${s%x*} ${s#*x}"; done; done | xargs -P 5 -L 1 bash -c 'n=$(basename $0 .html); timeout 170 node /home/claude/qa/sweep.js $0 $1 $2 /home/claude/qa/sw3/${n}_$1x$2 1 >> /home/claude/qa/sweep_results.jsonl'
