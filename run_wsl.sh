#!/usr/bin/env bash
set -euo pipefail
export PATH="$HOME/micromamba/envs/teb/bin:$PATH"
export TEB_COURSE="$HOME/TEB-training-SAR-2026"
export TEB_SCHOOL_WORK="$HOME/teb-jhb-work"
export TEB_EX01_OUT="/mnt/c/Users/MthethoSovara/TEB-johannesburg-ex01/outputs"
python /mnt/c/Users/MthethoSovara/TEB-johannesburg-ex01/run_ex01.py
