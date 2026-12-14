#!/bin/bash
# build_word.sh kind "Output name.docx"
set -e
cd /home/claude/kit
node templates.js "$1" /tmp/$1-a.docx
python3 -I ../link_numbering.py /tmp/$1-a.docx /tmp/$1-b.docx
python3 -I ../embed_fonts.py /tmp/$1-b.docx "$2"
