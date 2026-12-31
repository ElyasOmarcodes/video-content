#!/bin/bash
# wait.sh NAME... : wait until the renders start / end, then fetch them
cd "$(dirname "$0")"; . ../v/bin/activate; export KAGGLE_USERNAME=x KAGGLE_KEY=0123456789abcdef0123456789abcdef
w(){ until kaggle kernels status elyasomar/film-wt-$1 | grep -qE "COMPLETE|ERROR|CANCEL"; do sleep 8; done; date; python3 farm.py log $1 15 | grep -E "frames|ERR|FAIL|DONE|status|PROG" ; python3 farm.py get $1 | tail -1; }
for n in "$@"; do w $n & done; wait
