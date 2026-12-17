# Operations Performance & MIS Reporting Automation

<p align="center">
  <strong>An end-to-end Operations MIS solution for productivity, attendance, task tracking and management reporting.</strong>
</p>

<p align="center">
  <a href="https://share.streamlit.io/deploy?repository=rishibhor326-lgt/operations-mis-automation&branch=main&mainModule=app.py">
    <img src="https://static.streamlit.io/badges/streamlit_badge_black_white.svg" alt="Deploy to Streamlit">
  </a>
  <a href="https://github.com/rishibhor326-lgt/operations-mis-automation">
    <img src="https://img.shields.io/badge/GitHub-Repository-181717?logo=github" alt="GitHub repository">
  </a>
  <img src="https://img.shields.io/badge/Python-3.x-3776AB?logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/Streamlit-Dashboard-FF4B4B?logo=streamlit&logoColor=white" alt="Streamlit">
  <img src="https://img.shields.io/badge/Status-Portfolio%20Project-blue" alt="Portfolio project">
</p>

## Project Overview

This project demonstrates how operational data can be consolidated, validated, analysed and converted into management-ready MIS reports. It combines relational database analysis, Python data processing, spreadsheet reporting and an interactive dashboard.

The dashboard provides a consolidated view of employee productivity, attendance, task completion, turnaround time (TAT), team performance and overdue work.

## Dashboard

**Live dashboard:** Deploy this repository using the Streamlit button above. Once deployment is complete, add the generated public app URL here.

## Business Use Cases

- Monitor employee and team productivity.
- Track completed, pending and in-progress tasks.
- Review attendance patterns and attendance rate.
- Measure task turnaround time.
- Compare team output against defined daily targets.
- Identify overdue open tasks for operational follow-up.
- Generate structured Excel MIS reports and Google Sheets reporting outputs.

## Key Dashboard Metrics

The included demonstration dataset currently contains:

| Metric | Dataset value |
|---|---:|
| Employees | 30 |
| Total tasks | 389 |
| Completed tasks | 286 |
| In-progress tasks | 61 |
| Pending tasks | 42 |
| Task completion rate | 73.52% |
| Attendance records | 1,918 |
| Attendance rate | 92.58% |
| Completed tasks used for TAT | 286 |
| Average TAT | 1 day |

These are calculated from the repository's sample dataset and are not actual company performance figures. The overdue count is calculated dynamically against the date on which the dashboard runs.

## Features

- CSV data ingestion and consolidation.
- Data quality checks for missing, duplicate and invalid records.
- MySQL database with structured operational tables.
- SQL-based KPI and operational analysis.
- Pandas-based data transformation and reporting.
- Employee productivity and team performance analysis.
- Attendance and TAT calculations.
- Overdue task monitoring.
- Excel report generation using OpenPyXL.
- Google Sheets reporting integration.
- Interactive Streamlit dashboard with Plotly charts and team filters.

## Technology Stack

| Area | Tools |
|---|---|
| Programming | Python |
| Data processing | Pandas, NumPy |
| Database | MySQL, SQL |
| Spreadsheet reporting | Google Sheets, OpenPyXL |
| Dashboard | Streamlit, Plotly |
| Version control | Git, GitHub |

## Data Model

The project uses five operational datasets/tables:

- **employees** — employee identifiers, names, teams and employment status.
- **attendance** — employee attendance dates and attendance status.
- **tasks** — task assignment, due date, priority and current status.
- **task_history** — task status transition history and timestamps.
- **team_targets** — daily team task targets and TAT target hours.

## Project Workflow

1. Import operational CSV datasets.
2. Validate and clean source records.
3. Load structured data into MySQL.
4. Analyse operational performance using SQL.
5. Transform and aggregate data with Python and Pandas.
6. Generate Excel and Google Sheets reports.
7. Present KPIs and interactive analysis in Streamlit.

## Run Locally

1. Clone the repository:

   ```bash
   git clone https://github.com/rishibhor326-lgt/operations-mis-automation.git
   cd operations-mis-automation
   ```

2. Create and activate a virtual environment:

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

3. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

4. Run the dashboard:

   ```bash
   streamlit run app.py
   ```

The dashboard uses the version-controlled demonstration CSV files in `data/raw/`, so the Streamlit dashboard does not require a remote MySQL server. The MySQL database and SQL analysis modules remain part of the wider project workflow.

For database ingestion and MySQL reporting scripts, configure your own local database credentials using `.env.example`. Never commit your real `.env` file or service-account credentials.

## Deploy on Streamlit Community Cloud

1. Open [Streamlit Community Cloud](https://share.streamlit.io/).
2. Sign in with GitHub and authorize access to this repository.
3. Select repository `rishibhor326-lgt/operations-mis-automation`.
4. Select branch `main`.
5. Set the main file path to `app.py`.
6. Select **Deploy**.

No MySQL credentials are required for the CSV-powered public dashboard.

## Repository Structure

```text
operations-mis-automation/
├── app.py
├── data/
│   └── raw/
├── reports/
├── src/
│   ├── database/
│   ├── ingestion/
│   └── reporting/
│       ├── csv_analysis.py
│       ├── sql_analysis.py
│       ├── excel_report.py
│       └── google_sheets.py
├── .env.example
├── .gitignore
└── requirements.txt
```

## Data Disclaimer

The repository contains simulated/sample operational data created for learning and portfolio demonstration. Names, records and calculated metrics should not be interpreted as information about a real organisation or its employees.

## Author

**Rishi Bhor**  
[LinkedIn](https://www.linkedin.com/in/rishi-bhor-02a23b289) · [GitHub](https://github.com/rishibhor326-lgt)
