# Semester Week 16 Progress Report

## Completed Work

Executed the full project test suite and recorded the results
in outputs/evaluation/week16-tests.xml.

Added data/zero_sales.csv to evaluate how the application handles
zero and missing values.

Added test_statistics_include_zero to verify that zero is included
in statistical calculations while missing values are excluded.

Updated the model instructions to clarify the meaning of valid
values and the difference between the mean and median.

Repeated the manual check through the Streamlit interface.

Final automated result: 37 passed in 3.73 seconds.

## Important Commits

- Commit hash: 042516c4188749e3f55b549d31f3d51864eb331a
- Description: Evaluated statistics with zero values, added a regression test, clarified model explanations, and saved evaluation results.
- Link: https://github.com/aknurerjankyzy14-spec/css4007-ai-agents-final/commit/042516c4188749e3f55b549d31f3d51864eb331a

## Current Functionality

The application accepts CSV uploads and supports conversational
analysis through an LLM.

The model can select dataset inspection, descriptive statistics,
and chart creation tools.

The application supports line charts, bar charts, and histograms,
educational explanations, follow-up answers, tool execution logs,
and light and dark interface themes.

## Problems Encountered

All 36 existing automated tests passed during the initial evaluation.

However, an earlier model explanation described valid observations
as non-zero values. This wording was inaccurate because zero is
a valid numeric value.

Some explanations also used ambiguous wording for the median.

## Solutions

Added explicit statistical explanation rules to the system prompt.

Created a dataset containing 0, 100, 200, and one missing value.

The manual check returned:
- Total rows: 4.
- Valid numeric values: 3, including zero.
- Missing values: 1.
- Sum: 300.
- Mean: 100.
- Median: 100.

Added an automated regression test for this case.
The complete suite passed all 37 tests.
### Additional Evaluation: Air Quality Dataset

Tested city_day.csv with 29,531 rows and 16 columns.

AQI results were independently verified:
- Valid values: 24,850.
- Missing values: 4,681.
- Mean: approximately 166.46.
- Median: 118.
- Sum: 4,136,620.

The agent created an AQI histogram and correctly explained its axes
and exclusion of missing values.

The initial explanation incorrectly described 24,850 as odd.
After correction, the agent correctly explained that the median
uses the 12,425th and 12,426th sorted values.

This shows that correct tool results do not guarantee a fully
accurate model explanation. User correction worked in this case,
but automatic prevention of this error has not been demonstrated.

## What I Learned

Correct calculations do not automatically guarantee clear model
explanations. Both tool outputs and natural-language answers
need evaluation.

Zero and missing values must be distinguished explicitly.

Regression tests help preserve correct behavior after changes.
A passing test suite covers the documented cases, but does not
guarantee that every future model answer will be correct.

## Next Week

Prepare the final project report and update the setup documentation.

Run the final checks, prepare a working demonstration, and review
the code for the technical defense.

Record the final repository link and final commit hash.