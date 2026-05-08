cd ..\paper

pandoc phase15_summary.md `
  -o phase15_summary.pdf `
  --pdf-engine=xelatex `
  --toc `
  --number-sections `
  -V mainfont="Times New Roman" `
  -V geometry:margin=1in `
  -V fontsize=11pt