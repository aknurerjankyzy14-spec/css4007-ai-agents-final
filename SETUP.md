# Setup and Run

## Requirements

- Python 3.13.2, used for development.
- An OpenAI API key with access to gpt-4.1-mini.
- An internet connection for LLM requests.

## Installation

Open the project folder in a terminal and install:

```powershell
python -m pip install openai==3.46.0 python-dotenv==1.2.4 pandas==2.3.2 pytest==9.2.0 streamlit==1.68.0 matplotlib
```

## Configuration

Create a file named .env in the project root:

```dotenv
OPENAI_API_KEY=your_api_key_here
MODEL_NAME=gpt-4.1-mini
```

Replace the placeholder with your own API key.
Keep .env excluded from Git.

## Run the Web Interface

From the project root, execute:

```powershell
python -m streamlit run app.py
```

Open the Local URL printed in the terminal, normally:

http://localhost:8501

Keep the terminal running while using the application.
To stop it, press Ctrl+C in the terminal.

## Upload a Dataset

Upload a CSV file with:

- UTF-8 encoding.
- Comma-separated columns.
- A header row.
- At least one data row.
- A maximum size of 5 MB.
- A maximum of 50,000 data rows.

Extract ZIP archives before uploading.
Excel files are not directly supported.

Included synthetic examples:

- data/test_sales.csv
- data/second_sales.csv
- data/zero_sales.csv

Changing the uploaded dataset content resets the conversation.

## Interface

The left panel displays the dataset, row and column counts,
missing-value counts, and generated charts.

The right panel contains the conversation and quick requests.

Use the Night theme switch at the top to change between
lavender and dark themes. Switching themes preserves the
uploaded dataset and conversation.

Use the PNG download button below a generated chart to save it.

## Example Requests

```text
Which columns have missing values?
```

```text
Calculate the mean and median of sales and explain the results.
```

```text
Create a line chart of sales by month.
```

```text
Create a bar chart of sales by month and explain missing values.
```

```text
Create a histogram of sales and explain its axes.
```

```text
What is a median? Explain without analysing the table.
```

Requests may be written in Russian or English.
To request a particular response language, state it explicitly,
for example: "Answer in simple English."

Answer an educational question with another chat message.
You may also skip it or continue with a new request.

## Tools and Calculations

The LLM selects tools according to the request:

- inspect_dataset: dataset structure and missing-value counts.
- calculate_statistics: descriptive statistics for a numeric column.
- create_chart: line charts, bar charts, and histograms.

Statistics include total rows, valid count, missing count,
mean, median, minimum, maximum, and sum.

Zero is a valid numeric value and is included.
Missing values are excluded, not replaced with zero.

Line and bar charts use CSV row order with equally spaced
X positions. They do not automatically sort dates or aggregate
repeated X values.

Missing Y values remain gaps or marked missing positions.
Rows with missing X values are excluded.
Line and bar charts require unique non-missing X values.

Histograms group numeric observations into intervals.
Missing observations are excluded.

## Expected Results for Included Examples

| Dataset | Column | Valid | Missing | Mean | Median |
| --- | --- | --- | --- | --- | --- |
| test_sales.csv | sales | 3 | 1 | 200 | 200 |
| second_sales.csv | sales | 2 | 0 | 20 | 20 |
| zero_sales.csv | sales | 3 | 1 | 100 | 100 |

For zero_sales.csv, the valid values are 0, 100, and 200.
Their sum is 300. The zero is included in the calculation.

## Automated Tests

Run all application module tests:

```powershell
python -m pytest test_csv_tools.py test_agent_tools.py test_csv_agent.py test_chart_tools.py -v
```

Save machine-readable evaluation results:

```powershell
New-Item -ItemType Directory -Force outputs/evaluation
python -m pytest test_csv_tools.py test_agent_tools.py test_csv_agent.py test_chart_tools.py -v --junitxml=outputs/evaluation/week16-tests.xml
```

Latest observed student run during Week 16:

```text
37 passed in 3.73s
```

The suite covers:

- CSV loading and invalid or empty datasets.
- Statistics with missing values and zero.
- Invalid tool arguments and unavailable columns.
- Tool execution logs and file-operation failures.
- Agent responses with and without tools.
- Returning tool results and errors to the model.
- Conversation history and model-call limits.
- Chart creation and chart argument validation.

Agent workflow tests use mocked model responses.
Passing them does not guarantee the correctness of every
future live LLM explanation.

## Additional Manual Evaluation

An external air-quality dataset, city_day.csv, was tested
with 29,531 rows and 16 columns.

Independently verified AQI results:

- Valid values: 24,850.
- Missing values: 4,681.
- Sum: 4,136,620.
- Mean: approximately 166.46.
- Median: 118.

The agent created a histogram and correctly explained its axes.

The initial explanation incorrectly described 24,850 as odd.
After user correction, the agent correctly explained that
the median uses the 12,425th and 12,426th sorted observations.

This limitation is documented in reports/week-16.md.
The external dataset is not included in the repository.

## Logs and Output Files

- outputs/tool_calls.jsonl: tool arguments, results, and timestamps.
- outputs/charts/: generated PNG charts.
- outputs/evaluation/week16-tests.xml: automated test results.

A request answered without tools adds no tool execution records.

## Terminal Programs

Run the tool-using agent:

```powershell
python csv_agent.py
```

It loads data/test_sales.csv and accepts a question.
Selected tools, arguments, results, and the answer appear
in the terminal.

After the explanation, an optional student answer can receive
feedback. Press Enter without typing to skip this step.

Run the local CSV demonstration:

```powershell
python csv_tools.py
```

Run the chart demonstration:

```powershell
python chart_tools.py
```

Run the original LLM API prototype:

```powershell
python week11_api.py
```

The local CSV and chart demonstrations do not need an API key.
The agent and API prototype require the configured model.

## Current Limitations

- Direct Excel upload is not supported.
- Grouping and aggregation of repeated X values are not implemented.
- CSV row order does not guarantee chronological order.
- LLM explanations can contain errors even when tool calculations
  are correct.
- Missing data can limit interpretation.
- Automated tests cover documented cases, not every possible input.

## AI Assistance

ChatGPT assisted with code, tests, interface design,
and documentation.

The student ran the application and tests locally,
reviewed the results, and recorded observed limitations.