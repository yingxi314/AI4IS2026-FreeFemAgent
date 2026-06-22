#!/usr/bin/env bash
set -e

export FREEFEM_BIN="/Applications/FreeFem++.app/Contents/ff-4.15/bin/FreeFem++"

./.venv/bin/python -m agent.freefem_agent \
  --task "Solve a steady-state heat conduction problem in a square plate with zero boundary temperature and uniform internal heat source." \
  --mesh-n 40 \
  --sample-n 80 \
  --source 1.0 \
  --boundary 0.0
