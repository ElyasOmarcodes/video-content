#!/bin/bash
# renders this scene with HyperFrames; about 4 s per frame on a 4-core CPU without a graphics card
cd "$(dirname "$0")"; export HYPERFRAMES_NO_TELEMETRY=1; CLI="${HF_CLI:-npx hyperframes}"
time $CLI render -q delivery --crf 15 -w "${W:-2}" -o "${1:-output/html3d.mp4}"
