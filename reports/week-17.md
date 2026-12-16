# Semester Week 17 Progress Report

## Completed Work

Ran the final application test suite.
All 37 tests passed in 6.86 seconds.

Saved the results to outputs/evaluation/final-tests.xml.

Prepared the project overview in README.md and completed
reports/final-report.md with architecture, functionality,
evaluation results, limitations, and AI assistance disclosure.

Prepared the project files for final submission.
The live demonstration and technical defense remain to be completed.

## Important Commits

- Commit: 042516c4188749e3f55b549d31f3d51864eb331a
- Description: Added zero-value evaluation, a regression test,
  and clearer statistical explanation instructions.
- Link: https://github.com/aknurerjankyzy14-spec/css4007-ai-agents-final/commit/042516c4188749e3f55b549d31f3d51864eb331a

- Commit: 4ae36a8
- Description: Documented large CSV evaluation and the median
  explanation limitation.
- Link: https://github.com/aknurerjankyzy14-spec/css4007-ai-agents-final/commit/4ae36a8

- Commit: 99b71c5
- Description: Updated setup instructions and evaluation documentation.
- Link: https://github.com/aknurerjankyzy14-spec/css4007-ai-agents-final/commit/99b71c5

The final documentation and test-results commit will be identified
by the final hash provided with the submission.

## Current Functionality

The application supports CSV upload, dataset inspection,
descriptive statistics, and line, bar, and histogram charts.

The LLM selects registered tools, receives their execution results,
and generates explanations.

The application supports conceptual questions without tools,
educational dialogue, argument validation, structured tool errors,
execution logs, chart downloads, and two interface themes.

## Problems Encountered

No automated test failures occurred in the final run.

Manual evaluation previously found that a model explanation
incorrectly described an even observation count as odd,
although the calculated median was correct.

The model corrected the explanation after user feedback,
but automatic prevention of similar errors has not been demonstrated.

## Solutions

Clarified statistical explanation instructions.
Added a regression test confirming that zero is included
and missing values are excluded.

Documented the remaining explanation limitation in the
evaluation report, setup instructions, and final report.

Saved final automated results for review.

## What I Learned

Tool execution and natural-language explanations require
separate evaluation.

A passing test suite provides evidence for documented cases,
but does not guarantee every future model answer.

Clear setup instructions, execution logs, and honest reporting
of limitations help make the project reviewable.

## Next Week

No further development week is planned.

Submit the final repository URL and commit hash.
Demonstrate the working application and explain the architecture,
tool selection, tests, and limitations during the technical defense.