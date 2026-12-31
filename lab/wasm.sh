#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")"
export_flags=()
for func in __wasm_call_ctors paramsPtr trialPtr metricsPtr statePtr weigh restart manual flyFree gearCommand advance snapshot; do
 export_flags+=("-Wl,--export=$func")
done
python3 fields.py
"${ZIG_PYTHON:-../.venv/bin/python}" -m ziglang c++ -target wasm32-freestanding -nostdlib -fno-exceptions -fno-rtti -O3 -ffp-contract=off -Wl,--no-entry -Wl,--strip-all "${export_flags[@]}" -o engine.wasm web.cpp
"${ZIG_PYTHON:-../.venv/bin/python}" -m ziglang c++ -target wasm32-freestanding -nostdlib -fno-exceptions -fno-rtti -O3 -Wl,--no-entry -Wl,--strip-all \
 -Wl,--export=modelPtr -Wl,--export=modelSize -Wl,--export=posePtr -Wl,--export=capacity -Wl,--export=beginFrame -Wl,--export=part -Wl,--export=pick -o paint.wasm paint.cpp
