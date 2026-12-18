#!/bin/sh
set -eu
cd "$(dirname "$0")"
../semantic-ai/node_modules/.bin/esbuild atlas.js --bundle --loader:.md=text --external:obsidian --format=cjs --target=es2022 --outfile=main.js
