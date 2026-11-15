#!/usr/bin/env bash
# SPDX-License-Identifier: MIT
# Explicit dependencies only. No image pull, Git fetch, or install.
set -euo pipefail
repo_dir=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd -P)
image='zeek/zeek:9.0.1'
package_dir=''
usage() {
    printf '%s\n' 'Usage: bash tests/run-zeek-tests.sh --package-dir PATH [--image IMAGE]'
    printf '%s\n' 'PATH must be the clean upstream checkout at the extraction guide pinned commit.'
}
while (( $# )); do
    case $1 in
        --package-dir) (( $# >= 2 )) || { usage >&2; exit 2; }; package_dir=$2; shift 2 ;;
        --image) (( $# >= 2 )) || { usage >&2; exit 2; }; image=$2; shift 2 ;;
        -h|--help) usage; exit 0 ;;
        *) usage >&2; exit 2 ;;
    esac
done
[[ -n $package_dir && -d $package_dir ]] || { usage >&2; exit 2; }
package_dir=$(cd -- "$package_dir" && pwd -P)
docker image inspect "$image" >/dev/null
export PYTHONDONTWRITEBYTECODE=1
python3 "$repo_dir/Zeek-Tools/telnet-stream/tests/run-tests.py" --docker "$image"
python3 "$repo_dir/Zeek-Tools/telnet-investigator/tests/run-tests.py" --docker "$image"
python3 "$repo_dir/Zeek-Cheat-Sheets/zeek-file-extraction/tests/run-tests.py" \
    --image "$image" --package-dir "$package_dir"
