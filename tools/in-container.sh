#!/usr/bin/env bash
# Runs one command inside the study's pinned container (Dockerfile; image "snapshot-env", built
# earlier in the same job). Used by the Quarterly pull from the 15 Dec 2026 full dry run on, so
# the data is collected and scored in exactly the environment the monthly Rebuild check uses
# (author, 3 Dec 2026; docs/STATISTICAL_REVIEW_2026-10-24.md, point 8).
#
# The checkout is mounted at /work (outputs land in data/ as before) and /tmp at /tmp (the
# private repository checkout and the run's scratch files). Only the named variables below are
# passed in, and only when set; nothing else from the job's environment enters the container.
set -euo pipefail
pass=(NVD_API_KEY CLOUDFLARE_TOKEN RANSOMWARE_LIVE_KEY SEC_USER_AGENT VULNCHECK_TOKEN
      SHADOWSERVER_API_KEY SHADOWSERVER_API_SECRET SNAPSHOT_COUNT_CHECK RUN_URL
      GITHUB_TOKEN GH_TOKEN GITHUB_RUN_ID GITHUB_REPOSITORY GITHUB_SERVER_URL)
envs=()
for v in "${pass[@]}"; do
  if [ -n "${!v:-}" ]; then envs+=(-e "$v"); fi
done
exec docker run --rm --user "$(id -u):$(id -g)" -e HOME=/tmp -e SNAPSHOT_ROOT=/work -e PYTHONUNBUFFERED=1 \
  -v "$PWD:/work" -v /tmp:/tmp -w /work "${envs[@]}" snapshot-env "$@"
