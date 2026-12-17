# Transaction classification experiment

No model results have been recorded. Test whether worked examples improve accuracy without making the model more likely to guess.

1. Use the description and direction from [cases F07, F12 and F14](synthetic_data.csv). Keep the expected column hidden. F03 and F13 are demonstrations only.
2. Run prompt A in a fresh chat. Run prompt B in another fresh chat with the same model, settings and input order. Repeat with B first. Keep the original responses.
3. Record each prediction below. Score exact category matches out of three for each run. Separately record whether the unknown credit was flagged for review. Report counts and disagreements. Three cases cannot establish general accuracy.

**Prompt A**

> For each transaction, return its ID and one label from Income, Expense, Refund, Internal transfer or Needs review. Use only the description and direction. Choose Needs review when evidence is insufficient.

**Prompt B**

Use prompt A with these two examples before the same test rows.

> Salary credit → Income
> Purchase reversal credit → Refund

| Date | Tool and version | Settings | Run | Prompt | Case ID | Prediction | Expected | Match | Notes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |

Keep a private copy of the exact prompts and responses. Record revisions as new runs. Exclude identifying data from shared extracts.
