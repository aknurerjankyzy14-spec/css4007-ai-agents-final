# Setup and Run

## Requirements

- Python 3.13.2, used for development.
- An OpenAI API key with access to gpt-4.1-mini.
- An internet connection for LLM requests.

## Installation

Open the project folder in a terminal and install:

```powershell
python -m pip install openai==3.46.0 python-dotenv==1.2.4 pandas==2.3.2 pytest==9.2.0
```

## Configuration

Create a file named .env in the project root:

```dotenv
OPENAI_API_KEY=your_api_key_here
MODEL_NAME=gpt-4.1-mini
```

Replace the placeholder with your own key.
Keep .env excluded from Git.

## Week 11 — LLM Prototype

Run from the project root:

```powershell
python week11_api.py
```

The program prints the model name, question, and model answer.
To try another question, edit the question variable in week11_api.py.

Two real requests were completed:

1. Explain the meaning of the median.
2. Calculate the median of 10, 20, 30, 40.

The second request returned the correct result of 25.

## Week 12 — CSV Analysis

Run the CSV demonstration:

```powershell
python csv_tools.py
```

The program loads data/test_sales.csv and displays:

- Row and column counts.
- Column names and data types.
- Missing-value counts.
- Total rows and valid numeric observations.
- Mean, median, minimum, maximum, and sum.

The CSV demonstration runs locally without an API key.

The sample file contains synthetic data.
For the sales column, the expected results are:

- Total rows: 4
- Valid values: 3
- Missing values: 1
- Mean: 200
- Median: 200
- Minimum: 100
- Maximum: 300
- Sum: 600

## Automated Tests

Run:

```powershell
python -m pytest test_csv_tools.py -v
```

The latest local run completed with:

```text
8 passed in 0.60s
```

The tests cover CSV loading, missing values, statistics,
unknown columns, text columns, all-missing numeric columns,
empty files, and header-only files.

## Current Development Stage

The project includes a working LLM API prototype
and CSV analysis functions with eight passing tests.

LLM-selected analysis tools, educational explanations,
charts, and the Streamlit interface are planned
for subsequent development stages.

## AI Assistance

ChatGPT assisted with the code, tests, and documentation.
The student ran the programs and tests locally
and reviewed the results.
## Week 13 — Tool-Using CSV Agent

Run the agent:

```powershell
python csv_agent.py
```

The agent loads data/test_sales.csv and asks for a question.
It uses the model and API key configured in .env.

Example requests:

- Calculate the mean and median of sales and explain the results.
- Which columns have missing values?
- What is a median? Explain without analysing the table.
- Calculate the mean of profit.

The terminal displays selected tools, arguments,
results, and the final answer.

Tool execution logs are saved to outputs/tool_calls.jsonl.
A request answered without tools adds no tool execution records.

Run the CSV and dispatcher tests:

```powershell
python -m pytest test_csv_tools.py test_agent_tools.py -v
```

Observed development result: 16 passed in 0.57s.
## Week 14 — Educational Dialogue and Line Charts

Install the chart dependency:

```powershell
python -m pip install matplotlib
```

Run the agent:

```powershell
python csv_agent.py
```

Example statistics request:

```text
Calculate the mean of sales and explain it.
```

After the explanation, answer the understanding question.
Press Enter without typing to skip feedback.

Example chart request:

```text
Create a line chart of sales by month and explain missing values.
```

The agent prints the saved PNG path.
Open that file to view the chart.

Charts use CSV row order with equally spaced X positions.
Missing Y values remain gaps.
Repeated X values require aggregation, which is planned.

Run all current application tests:

```powershell
python -m pytest test_csv_tools.py test_agent_tools.py test_csv_agent.py test_chart_tools.py -v
```

Observed development result: 28 passed in 3.24s.

Conversation history is kept during the current program run.
## Week 15 — Upload Interface and Additional Charts

Install Streamlit:

```powershell
python -m pip install streamlit==1.68.0
```

The application also uses the previously listed libraries,
including matplotlib.

Start the interface from the project root:

```powershell
python -m streamlit run app.py
```

Open the Local URL printed in the terminal.
Keep the terminal running while using the application.

Upload a UTF-8 CSV file up to 5 MB and 50,000 rows.

Example files:

- data/test_sales.csv
- data/second_sales.csv

Example questions:

- Calculate the mean of sales and explain it.
- Create a bar chart of sales by month.
- Create a histogram of sales and explain the axes.

Answer an educational question by sending another chat message.
You may also continue with a new analysis request.

Generated charts appear below the answer.
Changing the uploaded dataset content resets the conversation.

The interface uses OPENAI_API_KEY and MODEL_NAME
from the local .env file.

To stop the application, press Ctrl+C in its terminal.

Run the current module tests:

```powershell
python -m pytest test_csv_tools.py test_agent_tools.py test_csv_agent.py test_chart_tools.py -v
```

Observed result before interface integration:

36 passed in 2.99s

The interface was manually checked for upload,
statistics, educational feedback, chart display,
and switching datasets.