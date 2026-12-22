cd /tmp/claude-0/s/980674709195/scratchpad/night; export BNC=3,2,2 PRE=FAST AMIN=3 ATH=.06
python3 wscene.py out 100 4 0 13.5 1
AMIN=8 ATH=.03 BNC=4,2,3 python3 wscene.py outstill 125 20 at 13.5 && cp outstill/00405.png out/still.png && echo ALLDONE
