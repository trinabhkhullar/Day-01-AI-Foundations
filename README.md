# Day 1 | Testing financial prompts

[AI Lab index](https://github.com/trinabhkhullar/mba-applied-finance-ai-lab) · [Next day](https://github.com/trinabhkhullar/Day-02-Advanced-Prompting)

Run `python FinAssist-AI/app.py` to reproduce 22 synthetic cases. Use `python FinAssist-AI/app.py --case F07` to inspect an unexplained credit. The [comparison protocol](FinAssist-AI/prompt_log.md) is ready for live tests.

[FinAssist AI](FinAssist-AI/)

## Problem and method

How much does a clearer prompt improve financial classifications? Compare the same tasks in ChatGPT, Claude and Gemini. Keep the underlying data fixed and vary one instruction at a time.

| Experiment | What to record |
| --- | --- |
| Tokenisation and context | Input length, period, units and missing inputs |
| Temperature | Variation across runs where the setting is available |
| Zero-shot | Five finance tasks with no worked examples |
| Few-shot | Two classification prompts with labelled examples and an ambiguous case |
| Verification | At least three claims checked against calculations or primary sources |

## Results and errors

The [reference cases](FinAssist-AI/test_results.csv) provide expected answers. Model comparisons and the personal reflection remain open. Record real prompt versions and failures in the [comparison log](comparison.csv). For each verified claim, save the supporting formula or primary source. Finish with a 100-word personal reflection on responsible AI use.

## Automated checks

Run `python -B check.py` from the repository root with Python 3.10–3.15. GitHub Actions runs the same checks on pushes and pull requests to main. Review each file before publishing. Keep credentials, student identifiers, workbooks and private submissions outside the repository.

Part of Trinabh Khullar’s Applied Finance AI Lab. AI assisted with code and documentation.
