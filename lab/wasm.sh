#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")"
export_flags=()
for func in __wasm_call_ctors paramsPtr trialPtr metricsPtr statePtr restart manual flyFree gearCommand advance snapshot; do
 export_flags+=("-Wl,--export=$func")
done
python3 fields.py
"${ZIG_PYTHON:-../.venv/bin/python}" -m ziglang c++ -target wasm32-freestanding -nostdlib -fno-exceptions -fno-rtti -O3 -ffp-contract=off -Wl,--no-entry -Wl,--strip-all "${export_flags[@]}" -o engine.wasm web.cpp
