#!/bin/bash
# p.sh LOAD|- "SEQ" [timeout] [iso] ; EXTRA lua via $X
l=""; [ "$1" != "-" ] && l="LOAD='$1'"
L="SEQ=[==[$2]==] $l $X" TAG=$$ python tools/run.py tools/play.lua ${3:-50} $4
