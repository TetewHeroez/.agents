---
name: latex-compile
description: >-
  Compile LaTeX documents (.tex) in this thesis workspace with SyncTeX enabled
  (-synctex=1) and Biber bibliography resolution. Use whenever compiling or
  rebuilding Proposal Tesis.tex or any LaTeX file so PDF double-click
  inverse/forward search remains active.
---

# LaTeX Compilation with SyncTeX

Always compile LaTeX documents in this workspace with `-synctex=1` so the viewer's double-click inverse search (jumping from the PDF back to the exact line in `.tex`) stays working after every build.

## Rules

1. **Always pass `-synctex=1`:** Never invoke `pdflatex` without `-synctex=1`. Keep output in non-stop batch mode (`-interaction=nonstopmode`).
2. **Windows MiKTeX execution:** On this Windows workspace, run `pdflatex` and `biber` with `BypassSandbox: true` because MiKTeX accesses its user configuration/registry outside the sandbox.
3. **Choose the right build sequence:**
   - **When citations, `.bib`, `.cls`, or cross-references changed:** run the full sequence:
     ```powershell
     pdflatex -synctex=1 -interaction=nonstopmode "Proposal Tesis.tex"; biber "Proposal Tesis"; pdflatex -synctex=1 -interaction=nonstopmode "Proposal Tesis.tex"; pdflatex -synctex=1 -interaction=nonstopmode "Proposal Tesis.tex"
     ```
   - **When only body prose/figures changed:** run `pdflatex -synctex=1 -interaction=nonstopmode "Proposal Tesis.tex"` twice (so page numbers, list of figures/tables, and `.synctex.gz` settle).
   - **When compiling research notes (`Catatan/Catatan Tesis.tex`):** run from the `Catatan` directory (relative `\input{arsip/...}` paths require it, and no `biber` pass is needed because it uses `\begin{thebibliography}`):
     ```powershell
     Set-Location "Catatan"; pdflatex -synctex=1 -interaction=nonstopmode "Catatan Tesis.tex"; pdflatex -synctex=1 -interaction=nonstopmode "Catatan Tesis.tex"
     ```
4. **Avoid UTF-8 BOM in generated `.tex` files:** On Windows PowerShell 5.1, never use `Set-Content -Encoding UTF8` or `Out-File -Encoding UTF8` to write `.tex` files (the BOM breaks `\input{...}` mid-document). Use Python `encoding="utf-8"` or `[System.Text.UTF8Encoding]::new($false)`.

## Layout and Float Hygiene

When verifying or adjusting LaTeX layout after compilation, enforce these
visual quality standards:

1. **Concise captions:** keep figure and table captions brief (1 to 2 lines).
2. **Avoid float-induced whitespace:** prevent large empty gaps caused by
   figures or tables jumping to the next page by adjusting figure/table sizing,
   float placement specifiers, or local text/spacing density.
3. **No orphan headings:** never leave a section or subsection heading stranded
   at the bottom of a page separated from its primary table, figure, or opening
   paragraph.
4. **No doubled reference prefixes:** confirm rendered PDF text does not
   contain duplicated labels (such as `Figure Figure` or `Table Table`) when
   the `.cls` file auto-prepends prefixes to `\ref{...}`.

## Verification

After every compilation:
1. Check that the command exited with code `0`.
2. Confirm the matching `.synctex.gz` exists and shares the same timestamp as the compiled `.pdf` (`Proposal Tesis.pdf` or `Catatan/Catatan Tesis.pdf`).
3. Inspect the `.log` for zero `!` errors, zero undefined citations/references, zero `multiply defined` labels, and zero newly introduced `Overfull \hbox` warnings (for `Proposal Tesis.tex`, compare against the pre-existing `6.1057pt` warning in Bab 2.1).
4. When modifying TikZ diagrams, tables, floats, or page layout, visually inspect the affected PDF pages using `read_file` with `ContentLayers: ["page_image"]` and `MediaResolution: "high"` (one page per call for reliable image rendering) to verify alignment, readability, zero overlapping labels, and no orphan headings or large empty spaces.
