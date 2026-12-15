#!/usr/bin/env bash
# usage: bash kb/claude_release_chain.sh FIRST LAST  -- ordered finalize, waiting for previous receipts
cd "$(dirname "$0")/.."
for n in $(seq $1 $2); do b=$(printf b%03d $n)
  until bash kb/claude_finalize.sh $b; rc=$?; [ $rc -ne 3 ]; do sleep 30; done
  [ $rc -eq 0 ] || { echo "STOP at $b rc=$rc"; exit $rc; }
done; echo "CHAIN DONE $1-$2"
