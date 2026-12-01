#!/usr/bin/env bash
set -euo pipefail
export PATH="$HOME/micromamba/envs/teb/bin:$PATH"
export TEB_EX01_OUT="/mnt/c/Users/MthethoSovara/TEB-johannesburg-ex01/outputs"
export TEB_DISTRICT_RUNS="$HOME/teb-jhb-runs/runs/districts"
python /mnt/c/Users/MthethoSovara/TEB-johannesburg-ex01/replot_volume.py
