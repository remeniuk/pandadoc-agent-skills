# Changelog

New skill = minor version. Fix to a skill = patch.

## 0.1.0 (unreleased)

- New skill `pandadoc-spreadsheet-table` 0.1.0: Excel or Google Sheets range, CSV or a table screenshot as a
  native table with merges, fills, number formats and widths; formulas kept in document metadata and
  recomputed when an input changes. Field-tested on 59 production table screenshots.
- New skill `pandadoc-key-terms-summary` 0.1.1: "Key terms at a glance" box at the top of a contract,
  every term with its section, worked-out term end, renewal notice deadline and term value; flat list
  for short letters; refresh after the terms change. Evals: 4 cases (see evals/pandadoc-key-terms-summary).
- New skill `pandadoc-process-steps` 0.1.0: process, method or next-steps section as a native table in
  one of three layouts (step strip, step cards, vertical timeline), chosen by the steps' count and length,
  coloured from the document. Replaces pasted process diagrams. Evals: 4 cases on 3 fixtures.
- Repository skeleton: plugin marketplace, skill template, gallery, public-content check.
- `pandadoc-gantt-chart` 0.3: day, week and month scales; relative axes (Week 1, Day 0) next to
  calendar ones; chains of durations with ranges and a lighter tail; milestones; bars placed inside a
  column; repair flow; bars anchored left with fit 0.90 (survives ~8 % narrower columns). Evals: 9 cases.
- New skill `pandadoc-gantt-chart`: Gantt chart with filled bars inserted into an existing document as a
  native table, styled from the document. Evals: 4 cases, all passing (see evals/pandadoc-gantt-chart).
