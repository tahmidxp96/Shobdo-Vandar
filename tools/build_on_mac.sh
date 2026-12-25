#!/bin/bash
# Runs what GitHub runs before a release, on this Mac: the unit tests, a full build and the lookup check.
# The dictionaries are left in build/en-bn and build/bn. Options go to kindle_dictionary_builder.py.
set -euo pipefail
cd "$(dirname "$0")/.."

tools/get_kindlegen.sh
python3 -m unittest discover -s tests
rm -f build/*/*.mobi      # so that a failed compile can't pass the check with an older file
python3 kindle_dictionary_builder.py --rebuild "$@"
python3 check_dictionaries.py build
