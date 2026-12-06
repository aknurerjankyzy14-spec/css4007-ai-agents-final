# Semester Week 14 Progress Report

## Completed Work

I improved the educational workflow of the CSV analysis agent.

The agent now explains statistical results using five sections:

- Result.
- Calculation method.
- Data used.
- Meaning and limitations.
- A question to check understanding.

I added conversation history for one student answer
and model-generated feedback.

I implemented a third LLM-callable tool, create_chart,
which generates a line chart and saves it as a PNG file.

I added five agent workflow tests and seven chart tests.

## Important Commits

- Commit hash: b60263d2f14b9442f0f2c116314362760c22c255
- Description: Added educational feedback and agent workflow tests.
- Link: https://github.com/aknurerjankyzy14-spec/css4007-ai-agents-final/commit/b60263d2f14b9442f0f2c116314362760c22c255

- Commit hash: 9de538756201344c609d7142a73c8b8ba1bc9320
- Description: Added LLM-selected line charts and chart tests.
- Link: https://github.com/aknurerjankyzy14-spec/css4007-ai-agents-final/commit/9de538756201344c609d7142a73c8b8ba1bc9320

## Current Functionality

The agent supports three tools:

- inspect_dataset
- calculate_statistics
- create_chart

It can explain calculations and missing-value handling,
ask an understanding question, and evaluate one student answer.

Conversation history is kept in memory during the program run.

The chart tool validates column names, numeric Y values,
duplicate X values, and the availability of observations.

It creates a line chart in CSV row order.
X positions have equal spacing.
Missing Y values remain gaps and are marked Missing.
Rows with missing X values are excluded and counted.

Charts are saved in outputs/charts.
Tool execution results are recorded in outputs/tool_calls.jsonl.

## Problems Encountered

The first educational question asked why the mean and median
were equal, although the individual observations were not
shown in the explanation.

During history integration, a TypeError occurred because
ask_agent did not yet accept the messages parameter.

The first chart explanation omitted the PNG path
and offered to investigate missing-value causes.

## Solutions

I refined the prompt to ask a question directly supported
by the explanation, such as why the sum is divided by
the valid count.

I updated ask_agent to accept and preserve conversation history.

I refined chart instructions to include the exact PNG path,
axis descriptions, missing-value handling,
and a short understanding question.

I added automated tests for tool-result handling,
conversation history, request limits, and chart creation.

## What I Learned

I learned how to preserve messages across an explanation
and a student's answer.

I learned that educational questions should be answerable
from the information already presented.

I also learned how to save matplotlib charts,
preserve gaps for missing values, and test generated PNG files.

## Next Week

I will improve reliability and failure handling.

I will add bar charts and histograms, expand validation tests,
and continue the planned Streamlit file-upload interface.

I will also check how the educational workflow behaves
on additional datasets and requests.

## Evaluation Results

Automated test command:

python -m pytest test_csv_tools.py test_agent_tools.py test_csv_agent.py test_chart_tools.py -v

Observed result:

28 passed in 3.24s

The suite includes:

- 8 CSV tests.
- 8 dispatcher and logging test cases.
- 5 agent conversation workflow tests.
- 7 chart tests.

Agent workflow tests use controlled model responses.
They check direct answers, returning tool results and errors,
preserving history, and disabling tools on the final allowed call.

Chart tests check PNG creation, missing columns, nonnumeric Y,
duplicate X, all-missing Y, excluded missing X,
and unique output paths.

### Live Educational Checks

For sales, the agent correctly explained:

- Total rows: 4
- Valid observations: 3
- Missing values: 1
- Sum: 600
- Mean: 200

It asked why the sum was divided by 3 rather than 4.

It accepted the correct explanation that one value was missing.
It rejected the incorrect claim that the missing value
was automatically treated as zero.

### Live Chart Check

The model selected create_chart with:

- x: month
- y: sales

The tool created a PNG with three valid Y values
and one missing Y value.

The final response included the saved path,
axis explanations, and missing-value handling.

The agent asked whether a missing point meant zero.
It correctly accepted the answer that the value was absent.

A sample PNG is stored at:

outputs/charts/line_8c88336571ba43b7af6459eb65cb778d.png

Automated checks confirmed PNG creation.
Visual review of the saved example remains to be recorded.

## Current Limitations

The application currently loads the prepared local CSV.
The interface for uploading another file is planned.

Chart creation currently supports line charts.
Bar charts, histograms, and aggregation are planned.

Educational feedback is generated by the model.
The live examples were reviewed manually.

## AI Assistance

ChatGPT helped draft the educational prompt, conversation
changes, chart code, tests, and documentation.

I ran the application and tests locally and reviewed
the actual model responses.