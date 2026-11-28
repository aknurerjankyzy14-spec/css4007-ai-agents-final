# Project Proposal — Semester Week 10

## Project Title

CSV Data Analyst Assistant

Student: Erzhan Aknur  
Course: CSS 4007 — Artificial Intelligence

Project refinement after Week 13:
The application will focus on helping beginners understand
descriptive statistics through analysis of their CSV files.

## Problem Description

Students can obtain statistical results from software,
but they may find it difficult to understand how a result
was calculated and what it means.

Missing values can also change the number of observations
used in a calculation. Beginners may overlook this issue.

This application will let students ask questions about
a CSV file in natural language.

An LLM will select suitable tools. Python functions will
inspect the data, calculate statistics, and create charts.
The model will explain the actual results in simple language.

The educational workflow will show the result, explain
the calculation, describe the observations used, and state
relevant limitations. It will also offer a short question
to help the student check their understanding.

## Target Users

- Students learning introductory statistics.
- Statistics and data science students practising data analysis.
- Beginner analysts who need explanations of basic results.

## Selected Difficulty

C — Intermediate.

The application will use a real LLM to select and call
registered tools.

It will validate tool arguments, execute Python functions,
return their results to the model, and generate explanations
based on those results.

It will support questions that do not need tools,
record tool execution logs, and include at least eight
application test cases.

## Expected Functionality

- Load one CSV file for analysis.
- Display column names, data types, row count, and missing values.
- Calculate count, mean, median, minimum, maximum, and sum.
- Report total rows, valid observations, and excluded missing values.
- Explain how the requested statistic is calculated.
- Explain what the result means within the available data.
- State limitations supported by the data, such as missing values.
- Offer a short question for checking understanding.
- Create bar charts, line charts, and histograms.
- Answer general statistical questions without tools.
- Handle invalid inputs, unavailable information, and tool or API failures.
- Record tool calls and results.

The initial version supports UTF-8 CSV files with a header row,
up to 5 MB and 50,000 rows.

The current terminal prototype loads a local file.
A Streamlit interface with file upload is planned.

## Proposed Functions

### 1. load_dataset(file_path) -> pandas.DataFrame

- Purpose: validate and load a local CSV file.
- Inputs: a file path.
- Outputs: a pandas DataFrame or an exception describing the problem.
- Dependencies: pathlib and pandas.

The current implementation checks the file extension,
file size, row limit, and whether the table contains data.

The planned interface will also support uploaded CSV files.

### 2. inspect_dataset(dataframe) -> dict

- Purpose: describe the structure and quality of the active dataset.
- Inputs: a pandas DataFrame.
- Outputs: row count, column count, column names, data types,
  and missing-value counts.
- Dependencies: pandas.

### 3. calculate_statistics(dataframe, column: str) -> dict

- Purpose: calculate descriptive statistics for a numeric column.
- Inputs: the active DataFrame and an exact column name.
- Outputs: column name, total rows, valid count, missing count,
  mean, median, minimum, maximum, and sum.
- Dependencies: pandas.

Missing values are excluded from calculations and reported.
Unknown columns, nonnumeric columns, and numeric columns
without valid observations produce clear errors.

The returned sum and valid count support an explanation
of the mean calculation.

### 4. create_chart(dataframe, chart_type: str, x: str,
   y: str | None = None, aggregation: str | None = None) -> dict

- Purpose: create a chart from validated dataset columns.
- Inputs: the active DataFrame, chart type, column names,
  and an optional aggregation.
- Outputs: a chart artifact reference, title,
  and a description of the plotted data.
- Dependencies: pandas, matplotlib, and an output directory.
- Status: planned.

Allowed chart types will be bar, line, and histogram.
The function will validate that column types are suitable.

If repeated x values require aggregation, the agent will
ask the user to select a suitable operation.

### 5. execute_tool(name: str, arguments_json: str,
   dataframe) -> dict

- Purpose: validate and execute a model-selected tool.
- Inputs: tool name, JSON arguments, and the active DataFrame.
- Outputs: a structured success result or error.
- Dependencies: json, registered CSV functions,
  datetime, pathlib, and log storage.

The dispatcher accepts registered tool names and checks
required arguments, their types, and unexpected fields.

It records the tool name, parsed arguments,
timestamp, and result or error.

### 6. ask_agent(client, model: str, dataframe,
   question: str) -> str

- Purpose: manage the LLM-tool conversation.
- Inputs: an API client, model name, active DataFrame,
  and user question.
- Outputs: a final answer based on tool results
  or an explanation of unavailable information.
- Dependencies: OpenAI Python SDK, tool schemas,
  dispatcher, and json.

The current implementation permits up to six model calls
per request and can answer general questions without tools.

The educational response will include relevant calculations,
data usage, interpretation, limitations, and a short
understanding question when appropriate.

## Proposed Agent Tools

### inspect_dataset

The LLM can call this tool without arguments.
The application supplies the active DataFrame.

It provides the actual column names, types,
and missing-value counts.

### calculate_statistics

The LLM supplies the column argument.
The application supplies the active DataFrame.

It calculates numerical results and reports how many
observations were used and excluded.

### create_chart

This planned tool will let the LLM request a chart
using validated chart types and column names.

The model will select tools according to the request.
The application will return their actual results to the model.

Uploaded values, column names, and tool results will
be treated as data rather than instructions.

## Model Selection

The application uses gpt-4.1-mini through the OpenAI API.

During Week 11, the initial plan changed from local Qwen
through Ollama to an API-based model because the installer
download failed and another attempt was very slow.

Real API requests and model-selected tool calls
were demonstrated during development.

The API key is loaded from a local .env file,
which is excluded from Git.

## Architecture

The technologies are:

- Python for application logic.
- pandas for CSV processing and statistics.
- OpenAI Python SDK for model requests.
- JSON schemas for tool definitions.
- JSONL files for tool execution logs.
- pytest for automated tests.
- matplotlib for planned charts.
- Streamlit for the planned interface.

```mermaid
flowchart TD
    U["User question"] --> M["LLM"]
    M --> D["Validated tool dispatcher"]
    D --> T["CSV analysis tools"]
    T --> L["Tool execution log"]
    T --> M
    M --> A["Explanation and understanding question"]
```

Workflow:

1. Load and validate a CSV file.
2. Accept a user question.
3. Let the LLM decide whether a tool is required.
4. Validate and execute any selected tool.
5. Record the tool execution.
6. Return the result to the LLM.
7. Generate an explanation grounded in the result.
8. Display the answer and any chart.

For general questions, the model can answer directly.

The educational explanation will cover relevant parts
of the following structure:

- Result.
- Calculation method.
- Number of observations used and missing values excluded.
- Meaning of the result.
- Limitations supported by the available information.
- One short question to check understanding.

The application will use request limits and API timeouts.
Python will execute registered functions.

## Example Requests

1. “Which columns are in this dataset, and where are the missing values?”
2. “Calculate the mean of sales. Explain the formula and how many values were used.”
3. “Find the median of sales and explain what it means.”
4. “Create a line chart of sales by month and explain what it shows.”
5. “What is the difference between mean and median?” — a general question.
6. “Calculate the mean of profit.” — explain if profit is unavailable.
7. “Explain the sales results and give me one question to check my understanding.”

## Evaluation Plan

Use a small student-created sales CSV with known results.
A second CSV with a different structure is planned
to check that the application supports other datasets.

For the existing sales example:

- Total rows: 4
- Valid sales values: 3
- Missing sales values: 1
- Sum: 600
- Mean: 200
- Median: 200
- Minimum: 100
- Maximum: 300

Sixteen automated tests passed during Week 13.
They cover CSV functions, tool dispatch, invalid arguments,
unknown tools, and log recording.

Four live scenarios demonstrated:

- Model-selected statistics and explanation.
- Dataset inspection.
- A general answer without tools.
- Handling an unavailable column.

Further evaluation will include:

- Automated tests of the model-tool conversation loop.
- Model and tool failures.
- Request limits and stopping behaviour.
- File-size and row-limit checks.
- Chart validation and creation.
- Analysis of a second CSV.
- Educational explanations and understanding questions.

Explanations will be reviewed against the tool results.
The review will check numerical accuracy, observation counts,
missing-value treatment, clear interpretation, and whether
claims are supported by the available information.

The understanding question must relate to the explanation
and be suitable for a beginner.

Test results, observed failures, and limitations will
be recorded in the weekly and final reports.

## Weekly Milestones

| Week | Planned Work |
| --- | --- |
| 10 | Select the topic and C level. Prepare the proposal, architecture, evaluation plan, and required fork. |
| 11 | Set up a real LLM connection, run initial requests, and document installation and configuration. |
| 12 | Implement CSV loading, validation, inspection, descriptive statistics, and initial tests. |
| 13 | Register at least two tools, demonstrate LLM-selected execution, add logs and dispatcher tests, and refine the educational focus. |
| 14 | Improve the full conversation workflow and error handling. Add consistent educational explanations and understanding questions. Begin chart integration. |
| 15 | Improve reliability, execution limits, chart handling, and the planned interface. Expand automated tests. |
| 16 | Evaluate the application using both CSV datasets and educational scenarios. Fix failures and update documentation. |
| 17 | Complete the final report and README. Submit the repository URL and final commit hash. Demonstrate and defend the application. |

AI assistance disclosure:
ChatGPT helped plan the project, draft implementation
and tests, refine the educational focus, and prepare documentation.
I run the application and tests locally, review the results,
and prepare to explain the implementation.