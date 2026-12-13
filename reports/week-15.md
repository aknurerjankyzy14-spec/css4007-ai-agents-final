# Semester Week 15 Progress Report

## Completed Work

I improved tool failure handling and expanded chart support.

The application now creates line charts, bar charts,
and histograms through an LLM-selected tool.

I added a Streamlit interface for uploading CSV files,
asking questions, receiving educational feedback,
and viewing generated charts.

I created a second synthetic CSV to check that the application
uses the uploaded dataset and resets the conversation
when the data changes.

## Important Commits

- Commit hash: 9559fd367d40bf1b33df2d4958af121ba6a66213
- Description: Added handling for chart file errors and logging failures.
- Link: https://github.com/aknurerjankyzy14-spec/css4007-ai-agents-final/commit/9559fd367d40bf1b33df2d4958af121ba6a66213

- Commit hash: 63a214d73b7edd832773a33e3005a827bdb553cc
- Description: Added bar charts, histograms, and validation tests.
- Link: https://github.com/aknurerjankyzy14-spec/css4007-ai-agents-final/commit/63a214d73b7edd832773a33e3005a827bdb553cc

- Commit hash: d2bc54a588ecf11b0c1d8a1b9035359b42b710f0
- Description: Added the Streamlit CSV upload, chat, and chart interface.
- Link: https://github.com/aknurerjankyzy14-spec/css4007-ai-agents-final/commit/d2bc54a588ecf11b0c1d8a1b9035359b42b710f0

## Current Functionality

The application supports:

- Uploading a UTF-8 CSV file up to 5 MB and 50,000 rows.
- Previewing the first 20 rows.
- Asking questions about the uploaded dataset.
- Inspecting columns, data types, and missing values.
- Calculating descriptive statistics.
- Creating line charts, bar charts, and histograms.
- Displaying generated charts below the model answer.
- Answering an educational question in the chat.
- Receiving model-generated feedback.
- Clearing the conversation.
- Resetting the conversation when dataset content changes.

The application reuses the existing ask_agent function,
CSV validation, tool dispatcher, and execution logs.

Chat history is stored in the current Streamlit session.

A failed request does not replace the previous successful
conversation history.

## Problems Encountered

A file operation could fail while saving a chart.
A log-writing failure could also interrupt the application.

The original chart tool supported only line charts.

During Streamlit startup, the terminal displayed
ConnectionResetError with WinError 10054.
Subsequent browser checks showed that the application
could load files and answer questions.
The underlying connection error has not been diagnosed.

## Solutions

File operation errors from tools are returned as structured
error results.

If log writing fails, the tool result remains available
and includes a logging_warning field.

I expanded the chart function and tool schema to support
line, bar, and histogram requests.

I connected the Streamlit interface to the existing agent
and used session state to preserve the conversation.

Uploaded files are validated through the existing CSV loader.
Temporary upload files are removed after loading.

Charts displayed in the interface are obtained from actual
successful tool results and checked against the chart directory.

## What I Learned

I learned how to handle file errors separately from
argument-validation errors.

I learned how bar charts and histograms use different inputs.
A histogram needs one numeric column and reports frequencies.
A line or bar chart uses X and numeric Y columns.

I also learned how Streamlit reruns the script after
user actions and how session state preserves uploaded data
and conversation history.

## Next Week

I will perform the Week 16 evaluation on both datasets,
including successful requests and controlled failures.

I will test invalid uploads, request limits,
API errors, and educational feedback more thoroughly.

I will review chart appearance, record remaining limitations,
improve documentation, and prepare the final demonstration.

## Evaluation Results

### Automated Tests

Command:

python -m pytest test_csv_tools.py test_agent_tools.py test_csv_agent.py test_chart_tools.py -v

The latest complete suite run before adding the Streamlit
interface returned:

36 passed in 2.99s

The suite includes:

- 8 CSV tests.
- 10 dispatcher and logging test cases.
- 5 agent workflow tests.
- 13 chart tests.

New tests cover chart file failures, log-writing failures,
bar chart creation, histogram creation, and invalid chart inputs.

The interface file also passed:

python -m py_compile app.py

The 36-test suite covers the underlying modules.
The Streamlit interface was checked manually.

### Live Chart Checks

The model selected a histogram for sales using:

chart_type: histogram
x: sales
y: null

The tool used three observed values and excluded one missing value.
The model correctly explained numeric intervals and frequencies.

The model selected a bar chart using:

chart_type: bar
x: month
y: sales

It reported three observed Y values and one missing Y value.
It explained that the missing value was not zero.

Educational feedback correctly accepted the student's answers
about histogram frequencies and missing values.

### Interface Checks

The Streamlit application opened locally in the browser.

Uploading data/test_sales.csv showed four rows and three columns.
The agent calculated the mean sales value as 200.
The student answered the understanding question
and received feedback in the chat.

A requested bar chart appeared below the answer.
This confirmed chart display in the interface.
Full visual review of all chart types remains planned.

Uploading data/second_sales.csv showed two rows and three columns.
The previous conversation was cleared.

For the new file, the agent returned:

- Sum: 40
- Valid observations: 2
- Missing values: 0
- Mean: 20

This confirmed that the calculation used the uploaded data.

## Current Limitations

The interface currently accepts CSV files.
Direct Excel workbook upload is not implemented.

Repeated X values require aggregation, which is not yet supported.

Conversation history is kept in the current session.
Refreshing or closing the browser session may reset it.

Educational feedback is generated by the model
and can still require review.

The test suite does not yet automate all interface,
API-failure, and upload-limit scenarios.

## AI Assistance

ChatGPT helped draft the reliability changes, chart support,
Streamlit interface, tests, and documentation.

I ran the code and tests locally and reviewed
the model responses and browser behaviour.