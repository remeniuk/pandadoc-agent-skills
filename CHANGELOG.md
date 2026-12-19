# Changelog

New skill = minor version. Fix to a skill = patch.

## 0.1.0 (unreleased)

- Repository skeleton: plugin marketplace, skill template, gallery, public-content check.
- `pandadoc-gantt-chart` 0.3: day, week and month scales; relative axes (Week 1, Day 0) next to
  calendar ones; chains of durations with ranges and a lighter tail; milestones; bars placed inside a
  column; repair flow; bars anchored left with fit 0.90 (survives ~8 % narrower columns). Evals: 9 cases.
- New skill `pandadoc-gantt-chart`: Gantt chart with filled bars inserted into an existing document as a
  native table, styled from the document. Evals: 4 cases, all passing (see evals/pandadoc-gantt-chart).
