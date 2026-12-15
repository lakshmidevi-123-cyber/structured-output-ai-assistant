# Structured Output AI Assistant

An offline mini project that routes fictional student service desk messages into four categories and validates structured JSON. **Execution mode: deterministic mock; it does not call an LLM.** The replies are fixed rules, not actual model-generated language.

## Create and run

Prerequisite: Python 3.10 or newer. There are no third-party dependencies.

From the project directory, run these exact commands in PowerShell:

```powershell
python --version
python assistant.py
python assistant.py --dataset data/held_out_cases.json
python assistant.py --show-prompt --prompt-version 2
python validator_demo.py
python independent_tasks.py
```

If `python` is not recognized on Windows, try `py` in place of `python`.

## What each part does

- **Prompt construction:** `build_prompt()` assembles instruction, few-shot examples, and the question. Two prompt versions live in `prompts/`. Constructing a prompt is only string preparation; no model receives it.
- **JSON parsing:** `json.loads()` turns JSON text into Python values. This alone does not ensure the data has the required shape.
- **Schema checks:** `validate_record()` separately checks object shape, allowed category, and non-empty reply, and raises a useful `ValidationError` for malformed data.
- **Language generation:** `mock_route()` uses keyword rules to select a category and fixed reply. No language generation or provider request occurs.

## Files

- `data/few_shot_examples.json`: three prompt design examples, including a date question.
- `data/test_cases.json`: twelve distinct messages, three per category.
- `data/held_out_cases.json`: four separate messages, one per category, not used as examples.
- `validator_demo.py`: valid and deliberately invalid structured output checks.
- `evaluation.csv`: results from the submitted local run (12/12 main category matches, 4/4 held-out matches, and 5/5 expected validator outcomes).
- `independent_tasks.py`: concise offline demonstrations for the remaining weekly learning topics.

## Guardrails and limits

Exam date and fee questions point to official notices; the mock does not invent values. Prompt version 2 says to treat quoted content as untrusted. This is a prompt instruction only; this offline rule-based mock does not interpret prompt text or provide model security. The keyword router can misclassify ambiguous wording, does not consult official notices, and is not suitable for real student support. No credentials or private data are needed.

## GitHub upload

Create an empty public or private repository on GitHub, then from this folder run:

```powershell
git init
git add .
git commit -m "Build offline structured output assistant"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/structured-output-ai-assistant.git
git push -u origin main
```

Replace `YOUR-USERNAME` with your GitHub username and use the repository URL GitHub shows you. Then share that repository URL in the LMS submission. Keep credentials out of the project.
