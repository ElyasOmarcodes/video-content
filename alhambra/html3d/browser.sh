#!/bin/sh
# HyperFrames starts the browser with a trimmed environment; put back the setting that picks the faster software renderer
export CHROMIUM_WEBGL_RENDERER=swiftshader-llvm-fast SWIFTSHADER_ANY_CHROMIUM=1 SWIFTSHADER_THREADS=0
exec /opt/pw-browsers/chromium_headless_shell "$@"
