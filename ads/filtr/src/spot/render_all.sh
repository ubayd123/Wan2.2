cd /tmp/claude-0/s/980674709195/scratchpad/spot; export BNC=2,1,1 PRE=FAST AMIN=3 ATH=.06
python3 sscene.py out 100 4 0 12.0 1
AMIN=8 ATH=.03 python3 sscene.py outstill 125 12 at 12.0 && cp outstill/00360.png out/still.png && echo ALLDONE
