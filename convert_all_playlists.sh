#!/bin/bash
# convert_all_playlists.sh
#
# Convert all Napster .txt playlists in a directory to Soundiiz CSVs
# using napster_to_soundiiz_csv.py.
#
# Usage:
#   ./convert_all_playlists.sh            # uses current directory
#   ./convert_all_playlists.sh /path/dir  # uses provided directory

set -Eeuo pipefail
IFS=$'\n\t'

info()  { printf 'INFO  %s\n' "$*"; }
warn()  { printf 'WARN  %s\n' "$*" >&2; }
error() { printf 'ERROR %s\n' "$*" >&2; }

PYTHON_SCRIPT_NAME="napster_to_soundiiz_csv.py"

# -------- Directory arg (defaults to CWD) --------
if [[ $# -eq 0 ]]; then
  DIR="$(pwd)"
else
  DIR="$1"
fi

if [[ ! -d "$DIR" ]]; then
  error "'$DIR' is not a directory."
  exit 1
fi

# -------- Locate the Python converter --------
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PYTHON_SCRIPT=""

for cand in "${SCRIPT_DIR}/${PYTHON_SCRIPT_NAME}" "${DIR}/${PYTHON_SCRIPT_NAME}"; do
  if [[ -f "$cand" ]]; then
    PYTHON_SCRIPT="$cand"
    break
  fi
done

if [[ -z "$PYTHON_SCRIPT" ]]; then
  error "Could not find ${PYTHON_SCRIPT_NAME} in:"
  error "  - ${SCRIPT_DIR}/${PYTHON_SCRIPT_NAME}"
  error "  - ${DIR}/${PYTHON_SCRIPT_NAME}"
  exit 1
fi

info "Using converter: $PYTHON_SCRIPT"
info "Processing directory: $DIR"

# -------- Gather .txt files (Bash 3.2 safe) --------
shopt -s nullglob
txt_files=( "$DIR"/*.txt )
shopt -u nullglob

if [[ ${#txt_files[@]} -eq 0 ]]; then
  warn "No .txt files found in: $DIR"
  exit 0
fi

# -------- Process each file --------
success=0
fail=0

for file in "${txt_files[@]}"; do
  base="$(basename "$file")"
  info "Converting: $base"
  if python3 "$PYTHON_SCRIPT" "$file"; then
    ((success++))
  else
    ((fail++))
    warn "Conversion failed: $base"
  fi
done

# -------- Summary --------
info "Done. Success: $success, Failed: $fail"
if [[ $fail -gt 0 ]]; then
  exit 2
fi
exit 0

