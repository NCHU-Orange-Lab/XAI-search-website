#!/usr/bin/env bash
# usage: bash kb/claude_release_resume.sh FIRST LAST
# Ordered release with retry (e.g. GitHub API rate limit 403): wait 15 min, up to 8 tries per batch.
cd "$(dirname "$0")/.."
for n in $(seq $1 $2); do b=$(printf b%03d $n)
  for t in 1 2 3 4 5 6 7 8; do
    bash kb/claude_finalize.sh $b; rc=$?
    [ $rc -eq 0 ] && break
    echo "retry $b try=$t rc=$rc"; sleep 900
  done
  [ -f kb/results/backfill/$b/release/pages_receipt.json ] || { echo "STOP at $b"; exit 2; }
done
echo "CHAIN DONE $1-$2"
