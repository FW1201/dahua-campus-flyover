#!/bin/sh
set -eu
mkdir -p work
clang++ -std=c++17 -O3 -fobjc-arc -framework Foundation -framework Metal renderer.mm -o work/render
