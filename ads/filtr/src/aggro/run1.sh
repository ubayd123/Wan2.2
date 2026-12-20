#!/bin/sh
# usage: run1.sh name NN
cd /tmp/claude-0/s/980674709195/scratchpad/four
rm -rf $1/frames && python3 stick.py $1 > $1/vis.log 2>&1 && python3 aud.py $1 > $1/aud.log 2>&1 && python3 mux.py $1 $2 > $1/mux.log 2>&1 && echo "OK $1" >> render.log || echo "FAIL $1" >> render.log
