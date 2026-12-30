#!/bin/bash
# needs: npm install three@0.188.0 esbuild (in this folder)
cd "$(dirname "$0")" && npx esbuild src/main.js --bundle --format=iife --minify --charset=utf8 --outfile=assets/scene.js
