cd /tmp/claude-0/s/980674709195/scratchpad/dom; export BNC=3,1,2 PRE=FAST
AMIN=3 ATH=.06 python3 scene.py out 100 4 0 7.6 1
AMIN=5 ATH=.04 python3 scene.py out 100 8 7.6 10.07 1
AMIN=3 ATH=.06 python3 scene.py out 100 4 10.0667 11.7 1
AMIN=8 ATH=.03 python3 scene.py outstill 125 14 at 11.8 && cp outstill/00354.png out/still.png && echo ALLDONE
