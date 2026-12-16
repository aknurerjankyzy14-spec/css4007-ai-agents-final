# Final Report

## Fork URL and Final Commit Hash

Fork URL:
https://github.com/aknurerjankyzy14-spec/css4007-ai-agents-final

The final submission commit hash will be obtained with
git rev-parse HEAD after committing all final files and
provided alongside the repository URL in the submission.

## Demonstrated Level and Functionality

Selected level: C — Tool-Using AI Agent.

Project: CSV Data Analyst Assistant.

The application helps users explore CSV datasets through
natural-language questions and educational explanations.

Implemented functionality:
- CSV upload and dataset preview.
- Dataset dimensions, column types, and missing-value counts.
- Descriptive statistics for numeric columns.
- Line charts, bar charts, and histograms.
- Optional learning questions and feedback.
- Conversation history within the current session.
- Light and dark interface themes.
- PNG chart downloads.
- Tool argument validation and execution logging.

The model selects tools according to the request.
General conceptual questions can be answered without tools.

## Setup and Execution

Full instructions are provided in SETUP.md.

Development environment:
- Windows PowerShell and PyCharm.
- Python 3.13.2.
- OpenAI API with gpt-4.1-mini.
- pandas, matplotlib, Streamlit, python-dotenv, and pytest.

The API key and model name are configured in a local .env file.
The .env file is excluded from Git.

Start the interface:

python -m streamlit run app.py

Start the terminal agent:

python csv_agent.py

## Architecture and Decisions

Workflow:

User request → LLM → tool selection → argument validation
→ Python tool execution → tool result → LLM explanation.

Main components:
- app.py: upload interface, chat, themes, and chart display.
- csv_agent.py: system prompt, model calls, and conversation history.
- agent_tools.py: tool schemas, validation, dispatch, and logging.
- csv_tools.py: CSV loading, inspection, and statistics.
- chart_tools.py: chart validation and PNG generation.

The LLM receives registered tool definitions and decides
whether and which tools to call.

Python functions perform the calculations and create charts.
Their structured results are returned to the model before
it generates an explanation.

Tool arguments are checked before execution.
Tool failures are returned as structured errors.
The agent limits the number of model calls.

Conversation state is reset when uploaded CSV content changes.
Changing the interface theme preserves the dataset and history.

## Evaluation Results and Limitations

Final automated result:
37 passed in 6.86 seconds.

Machine-readable results:
outputs/evaluation/final-tests.xml

Test files:
- test_csv_tools.py
- test_agent_tools.py
- test_csv_agent.py
- test_chart_tools.py

Tests cover dataset loading, statistical calculations,
zero and missing values, invalid arguments, unavailable columns,
logging failures, agent workflows, and chart validation.

Agent workflow tests use mocked model responses.
Live model behavior was evaluated separately through manual checks.

For data/test_sales.csv:
- Total rows: 4.
- Valid sales values: 3.
- Missing sales values: 1.
- Mean: 200.
- Median: 200.

For data/zero_sales.csv:
- Valid sales values: 0, 100, and 200.
- Missing sales values: 1.
- Mean: 100.
- Median: 100.
- Zero was included; the missing value was excluded.

An external city_day.csv dataset with 29,531 rows and
16 columns was also evaluated.

Verified AQI results:
- Valid values: 24,850.
- Missing values: 4,681.
- Sum: 4,136,620.
- Mean: approximately 166.46.
- Median: 118.

The agent created an AQI histogram and explained its axes.
Its initial explanation incorrectly described 24,850 as odd.
After user feedback, it correctly explained that the median
uses the 12,425th and 12,426th sorted observations.

Known limitations:
- LLM explanations can contain errors despite correct calculations.
- Passing automated tests does not guarantee every future answer.
- Direct Excel upload is not supported.
- CSV uploads are limited to 5 MB and 50,000 rows.
- Grouping and aggregation are not implemented.
- Line and bar charts require unique non-missing X values.
- Chart positions follow CSV row order rather than automatic date sorting.
- Missing observations can limit interpretation.

## Tool Selection Evidence (C/A)

Registered model-callable tools:

1. inspect_dataset
   Purpose: inspect dimensions, columns, types, and missing values.
   Model arguments: an empty JSON object.

2. calculate_statistics
   Purpose: calculate descriptive statistics for one numeric column.
   Model arguments: column.

3. create_chart
   Purpose: create a line chart, bar chart, or histogram.
   Model arguments: chart_type, x, and y.
   For a histogram, y is null.

Observed examples:

- A request for mean and median led to calculate_statistics.
- A request about columns and missing values led to inspect_dataset.
- A bar-chart request led to create_chart with chart_type="bar".
- A histogram request led to create_chart with chart_type="histogram".
- A conceptual median question was answered without tools.
- A request for unavailable profit data produced an explanation
  that the column was absent, without invented statistics.

Tool execution records are stored in outputs/tool_calls.jsonl.
Generated chart examples are stored in outputs/charts/.

The tool sequence is selected by the model rather than
implemented as a fixed sequence of function calls.

## State, Multi-step Trace, and Guardrails (A)

Not applicable — C level.

The project includes conversation history, argument validation,
error handling, and execution limits, but does not claim
completion of A-level requirements.

## Research Paper and Presentation (A)

Not applicable — C level.

## AI Assistance Disclosure

ChatGPT assisted with project planning, implementation,
tests, interface design, debugging, and documentation.

The student ran the programs and tests locally, reviewed
tool results and model answers, and recorded observed errors
and limitations.

The student is responsible for explaining the implementation
during the technical defense.