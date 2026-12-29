# Mathematical LaTeX proofreading checklist

## Prose and typography

- spelling, grammar, agreement, articles, prepositions, referents, and parallel
  structure;
- punctuation, capitalization, hyphenation, duplicated or omitted words;
- grammatical integration and punctuation of displays;
- terminology consistency and clear local transitions;
- awkward phrasing only when a meaning-preserving local correction is clear;
- zero em-dashes (`---` or Unicode U+2014) anywhere in prose (replace with
  commas, parentheses, or semicolons);
- discipline between prose and math symbols (no bare relation symbols like `>`
  or `<` floating as nouns inside sentences; break overly long symbol-heavy
  paragraphs with display math or structured items).

Preserve the author's English variant and individual style.

## LaTeX

- balanced braces and delimiters;
- matching environments and valid nesting;
- correct math mode, alignment markers, line breaks, and delimiter sizing;
- labels, references, equation references, citations, and duplicate keys;
- no doubled figure/table prefixes when the document class or a package
  auto-prepends the label to `\ref{...}`;
- structured equation numbering (`\begin{equation}\label{eq:...}` + explicit
  `\eqref{eq:...}` references for substantive definitions, theorems, lemmas,
  propositions, and core equations; unnumbered `\[...\]` or `align*` for
  routine auxiliary example calculations);
- theorem/equation names and local custom macros;
- package-specific syntax only when the preamble or project resolves it.

Do not convert between equivalent commands, environments, delimiter forms, or
line layouts merely for taste.

## Local mathematical consistency

- symbols, indices, primes, decorations, subscripts, and superscripts;
- operators, relations, signs, coefficients, constants, and parentheses;
- quantified variables, ranges, hypotheses, domains, and codomains;
- dimensions, degrees, arities, filtrations, and page indices;
- consistency between statement, proof, definition, and cited formula;
- whether prose accurately describes the adjacent equation.

Flag rather than repair anything requiring proof reconstruction or a global
choice of convention.

## Layout, captions, and page flow

- concise figure and table captions (1 to 2 lines);
- no large empty whitespace caused by floats jumping to a new page (flag
  oversized figures/tables or local spacing issues);
- no orphan section or subsection headings stranded at the bottom of a page
  separated from their primary table or figure.
