# Evals

One file per skill: `evals/<skill-name>.md` with 3–5 prompts a real user would type, the expected tool
calls, and what a correct page preview shows. Kept outside `skills/` so a skill folder can be copied
as-is into the official catalog (which keeps its evals in a separate Promptfoo harness).

Run each prompt in a clean session with only the PandaDoc connector and this plugin installed.
Record pass/fail and the model in the skill's section of `CHANGELOG.md`.
