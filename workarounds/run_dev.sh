#!/bin/sh
# run_dev.sh <python> <results dir>   development runs (about 10 minutes on 4 cores)
P=$1; O=$2; cd "$(dirname "$0")"; ALL="arithmetic relations"
sh run_blocks.sh $P $O/dev 60000 "$ALL" "0 1 2 3 4 5" random uniform
sh run_blocks.sh $P $O/dev 60000 "$ALL" "0 1 2" canonical uniform
sh run_blocks.sh $P $O/dev 60000 "$ALL" "0 1 2" random stress
echo ALLDONE
