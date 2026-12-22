cd /tmp/claude-0/s/980674709195/scratchpad/flame; export BNC=3,1,2 PRE=FAST AMIN=3 ATH=.06
python3 fscene.py out 100 4 0 7.6 1
python3 fscene.py out 100 6 7.6 10.1 1
python3 fscene.py out 100 4 10.1 11.9 1
AMIN=8 ATH=.03 python3 fscene.py outstill 125 16 at 11.9 && cp outstill/00357.png out/still.png && echo ALLDONE
