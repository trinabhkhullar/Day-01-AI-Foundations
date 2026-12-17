# FinAssist AI

**Offline reference implementation**  /  [Day overview](../)

## Problem

A salary credit and an unexplained bank credit can look alike. A finance assistant needs to know when to calculate, when to classify and when to ask for context.

## Method

The [system prompt](system_prompt.md) defines the proposed assistant. The [Python program](app.py) checks the underlying rules locally. It uses decimal arithmetic and a small lookup table. There is no connected language model or live deployment.

| Task | First input | Second input | Calculation |
| --- | --- | --- | --- |
| Current ratio | Current assets | Current liabilities | Assets ÷ liabilities |
| Debt to equity | Total debt | Shareholders’ equity | Debt ÷ equity |
| Working capital | Current assets | Current liabilities | Assets − liabilities |
| Profit | Revenue | Expenses | Revenue − expenses |
| Profit margin | Profit | Revenue | 100 × profit ÷ revenue |
| Classification | Description | Direction | Match a known pair or flag for review |

For numeric cases, use plain decimal amounts in INR lakh (up to 15 whole digits and seven decimal places). Keep both inputs in the same unit. Profit and working capital display at least two decimals and retain any additional precision down to one paisa. For example, 0.001 lakh is ₹100. Ratios and percentages display two decimals. The program checks the unit label but cannot detect a value entered on the wrong scale. Leave missing amounts blank. The calculator rejects negative inputs except for a loss in the profit margin calculation. For this exercise, zero denominators are undefined and negative equity requires separate analysis.

For classification, use the unit `category`. The four labels follow the exercise conventions. The classifier matches a description and direction together. It ignores extra spaces and case, recognises returned purchases and consulting fee credits, and leaves ambiguous entries for review. A vendor payment can also settle a previous payable, so check the underlying invoice before treating a payment as a new expense.

## Results

All 22 [synthetic cases](synthetic_data.csv) matched their [expected outputs](test_results.csv). With ₹240 lakh in current assets and ₹160 lakh in current liabilities, the current ratio is 1.50× and working capital is ₹80 lakh. Zero liabilities produce an undefined ratio. An unexplained credit stays unclassified.

Run from this folder with `python app.py`. Try `python app.py --case F07` to inspect the unidentified credit. Use `python app.py --write` to refresh the report after all cases pass. F17–F19 cover debt to equity, F20 checks a positive margin and F21–F22 cover malformed input and unsupported exponent notation.

## What AI got wrong

No live model has been measured here. The test to watch is F07. Calling every credit income would overstate income when the business receives a transfer or a refund. Use the [experiment log](prompt_log.md) to compare genuine responses with the reference cases.

The program accepts only the specified fields. It cannot parse arbitrary bank statements, authorise transactions or assess creditworthiness.
