cd /tmp/claude-0/s/980674709195/scratchpad/planet; export BNC=2,1,1 PRE=FAST AMIN=3 ATH=.06
python3 nscene.py out 100 4 0 15.6 1
AMIN=8 ATH=.03 python3 nscene.py outstill 125 16 at 15.6 && cp outstill/00468.png out/still.png && echo ALLDONE
