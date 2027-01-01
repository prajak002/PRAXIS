#!/bin/bash
# IJCAI-27 build on a machine with TeX Live: bash paper/ijcai/build.sh -> main.pdf, supplement.pdf
cd "$(dirname "$0")" || exit 1
for n in main supplement; do
  pdflatex -interaction=nonstopmode -halt-on-error $n.tex > $n.build.log 2>&1 || { tail -5 $n.build.log; exit 1; }
  [ $n = main ] && bibtex main >> $n.build.log 2>&1
  pdflatex -interaction=nonstopmode $n.tex >> $n.build.log 2>&1
  pdflatex -interaction=nonstopmode $n.tex >> $n.build.log 2>&1
  grep -cE "Citation .* undefined" $n.build.log
done
pdfinfo main.pdf | grep Pages   # limit: 7 pages of body plus at most 2 of references
