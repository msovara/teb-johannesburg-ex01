#!/usr/bin/env bash
set -euo pipefail
export PATH="$HOME/micromamba/envs/teb/bin:$PATH"
export TEB_COURSE="$HOME/TEB-training-SAR-2026"
export TEB_MODEL_ROOT="$HOME/teb-jhb-work/TEB-MSU-137fb776225a"
export TEB_EXE="$HOME/teb-jhb-work/build-137fb776225a/bin/TEB_offline_dev.exe"
export TEB_EX01_OUT="/mnt/c/Users/MthethoSovara/TEB-johannesburg-ex01/outputs"
python /mnt/c/Users/MthethoSovara/TEB-johannesburg-ex01/run_districts.py
