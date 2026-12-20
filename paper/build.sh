#!/bin/bash
# Build on a machine with TeX Live: bash paper/build.sh  -> paper/main.pdf
cd "$(dirname "$0")" && latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex > build.log 2>&1; tail -3 build.log; ls -la main.pdf 2>/dev/null
