#!/usr/bin/env bash
# Stage the nightly sync's patch, and refuse one that reaches outside docs/.
#
#   scripts/apply_docs_patch.sh <patch>
#
# docs-update.yaml fetches the documentation in one job and publishes it in
# another. The fetch job runs the updater and its dependencies over what it
# downloads, and holds no token that can write. The publish job holds the token
# that can push, and runs nothing but git, gh and this script. The patch is the
# one thing the first job hands to the second, so nothing about it is trusted:
# every change must be to a regular file under docs/, and not under
# docs/superpowers, which holds the project's own notes and not fetched
# documentation.
#
# The patch is applied to the index only. The working tree, this script
# included, is never written from it, and the commit is made from the index.
set -euo pipefail

refuse() {
  echo "::error::$1" >&2
  exit 1
}

PATCH="${1:?usage: apply_docs_patch.sh <patch>}"
[ -s "${PATCH}" ] || refuse "The documentation patch is missing or empty"

git diff --cached --quiet || refuse "The index already holds changes; the patch is applied to a clean checkout"

git apply --cached "${PATCH}" || refuse "The documentation patch does not apply to this checkout"

# Read back from the index what was staged, and judge that. NUL-separated, so
# a path with a newline or a quote in it is read as it is.
BAD=()
COUNT=0
while IFS= read -r -d '' META && IFS= read -r -d '' FILE; do
  COUNT=$((COUNT + 1))
  read -r _ MODE _ <<< "${META}"
  case "${FILE}" in
    docs/superpowers/*) BAD+=("${FILE}: the project's own notes") ;;
    docs/*)
      # 100644 is a regular file and 000000 a deletion. Anything else is a
      # symlink, an executable or a submodule.
      if [ "${MODE}" != "100644" ] && [ "${MODE}" != "000000" ]; then
        BAD+=("${FILE}: mode ${MODE}")
      fi
      ;;
    *) BAD+=("${FILE}: outside docs/") ;;
  esac
done < <(git diff --cached --raw --no-renames -z)

if [ "${#BAD[@]}" -gt 0 ]; then
  git reset --quiet
  printf '%s\n' "${BAD[@]}" >&2
  refuse "The documentation patch changes something other than a regular file under docs/. Nothing was staged"
fi

[ "${COUNT}" -gt 0 ] || refuse "The documentation patch changes nothing"
echo "Staged ${COUNT} changed files under docs/"
