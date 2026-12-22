# Changelog

New skill = minor version. Fix to a skill = patch.

## 0.1.0 (unreleased)

- `pandadoc-spreadsheet-table` 0.1.1: the recalculation recipe reads the saved formulas with
  `documents_details_get`. The call it named before does not return them.
- New skill `pandadoc-template-designer` 0.1.0: art-directed proposal, SOW and engagement letter templates in a company's brand across 10 design directions, with `[Token]` variables and 8 Client/Sender acceptance fields (signature, name, title, date). Offline eval suite covers all 10 direction examples and 5 eval cases (see evals/pandadoc-template-designer).
- New skill `pandadoc-spreadsheet-table` 0.1.0: Excel or Google Sheets range, CSV or a table screenshot as a
  native table with merges, fills, number formats and widths; formulas kept in document metadata and
  recomputed when an input changes. Field-tested on 59 production table screenshots.
- New skill `pandadoc-process-steps` 0.1.0: process, method or next-steps section as a native table in
  one of three layouts (step strip, step cards, vertical timeline), chosen by the steps' count and length,
  coloured from the document. Replaces pasted process diagrams. Evals: 4 cases on 3 fixtures.
- Repository skeleton: plugin marketplace, skill template, gallery, public-content check.
- `pandadoc-gantt-chart` 0.3: day, week and month scales; relative axes (Week 1, Day 0) next to
  calendar ones; chains of durations with ranges and a lighter tail; milestones; bars placed inside a
  column; repair flow; bars anchored left with fit 0.90 (survives ~8 % narrower columns). Evals: 9 cases.
- New skill `pandadoc-gantt-chart`: Gantt chart with filled bars inserted into an existing document as a
  native table, styled from the document. Evals: 4 cases, all passing (see evals/pandadoc-gantt-chart).
