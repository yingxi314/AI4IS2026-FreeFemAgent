#!/usr/bin/env bash
set -e

if [ -z "${FREEFEM_BIN:-}" ]; then
  echo "Error: FREEFEM_BIN is not set." >&2
  echo "Set it to the FreeFEM++ executable, for example:" >&2
  echo '  export FREEFEM_BIN="/path/to/FreeFem++"' >&2
  exit 1
fi

python -m agent.freefem_agent \
  --task "Solve a 2D Poisson heat conduction problem on a unit square plate with mesh 40, sample 80, source 1 and boundary 0."
