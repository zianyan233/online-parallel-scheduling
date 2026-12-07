#!/usr/bin/env bash
# Print the reference transcript on stdout. Compile and regenerate in isolation.
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
unset PYTHONOPTIMIZE
scripts=$(cd -- "$(dirname -- "$0")" && pwd)
scratch=$(mktemp -d)
trap 'rm -rf -- "$scratch"' EXIT
cd "$scratch"

cxx=${CXX:-g++}
"$cxx" -O3 -std=c++17 "$scripts/packing.cpp" -o packing
"$cxx" -O3 -std=c++17 "$scripts/verify_large.cpp" -o verify_large
for program in four five six; do
    python3 "$scripts/$program.py"
done

# Check that discovery reproduces the archived trees, then replay the archives.
data="$scripts/data"
cmp tree4.json "$data/tree4.json"
cmp tree5.json "$data/tree5.json"
gzip -dc "$data/tree6.json.gz" > archived6.json
cmp tree6.json archived6.json
python3 "$scripts/verify_trees.py" "$data"
for m in 8192 8193; do
    ./verify_large "$m" 888300 37 "$data/certificate_$m.txt"
done
python3 "$scripts/compare.py"
python3 "$scripts/randomized.py"
python3 "$scripts/controls.py" > controls.log || { cat controls.log >&2; exit 1; }
