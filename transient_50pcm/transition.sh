#!/usr/bin/env bash
# WSL Ubuntu-24.04. A new run directory is created for every solve.
set -eo pipefail
cd "$(dirname "$0")"
if [ ! -d ../problems ] || [ ! -d ../../bird ]; then
    echo "Run the WSL project copy under /home/zyj/projects/gthtr/transient_50pcm" >&2
    exit 2
fi
source /home/zyj/miniforge/etc/profile.d/conda.sh
conda activate moose
export METHOD=opt MOOSE_DIR=/home/zyj/projects/moose OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
ulimit -c 0
action="$1"
if [ "$#" -gt 0 ]; then shift; fi
case "$action" in
  status|"") python -c 'from scripts.run import APP,history,params; print("BOC",params("BOC")); print("Historical monitors",history()); print("Executable",APP,APP.exists()); assert APP.exists()' ;;
  build) python scripts/build.py ;;
  run) python scripts/run.py "$@" ;;
  test|preflight|check|full)
    root="$(mktemp -d "$HOME/projects/gthtr_case_XXXXXXXX")"
    echo "Case: $root/$action"
    case "$action" in
      test) python scripts/run.py "$root/test" --hold-ms 3 --after-ms 5 --window-ms 3 --field-interval 4 "$@" ;;
      preflight) python scripts/run.py "$root/preflight" --preflight-ms 20 --field-interval 10 "$@" ;;
      check) python scripts/run.py "$root/check" --check-only "$@" ;;
      full) python scripts/run.py "$root/full" "$@" ;;
    esac ;;
  *) echo 'Use status, build, run, test, preflight, check or full' >&2; exit 2 ;;
esac
