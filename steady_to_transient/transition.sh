#!/usr/bin/env bash
# Run from WSL. No solver is started by the default 'status' action.
set -eo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
cd "$here"
if [ ! -d ../problems ] || [ ! -d ../../bird ]; then
  printf '%s\n' 'Use the WSL project under /home/zyj/projects/gthtr/steady_to_transient' >&2
  exit 2
fi
source /home/zyj/miniforge/etc/profile.d/conda.sh
conda activate moose
export METHOD=opt MOOSE_DIR=/home/zyj/projects/moose OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
action="$(printf '%s' "$1")"
if [ "$#" -gt 0 ]; then shift; fi
case "$action" in
  build) python scripts/build.py ;;
  run) python scripts/run.py "$@" ;;
  series) python scripts/workflow.py "$@" ;;
  sample)
    folder="$(mktemp -d "$HOME/projects/gthtr_series_XXXXXXXX")"
    echo "Results directory $folder/cases"
    python scripts/workflow.py "$folder/cases" "$@" ;;
  status|"")
    python -c 'from scripts.run import APP,history,params; print("Historical monitors",history()); print("BOC",params("BOC")); print("Executable",APP,APP.exists()); assert APP.exists()'
    if [ -r results/summary.json ]; then cat results/summary.json; fi ;;
  *) echo 'Use status, build, run, series or sample' >&2; exit 2 ;;
esac
