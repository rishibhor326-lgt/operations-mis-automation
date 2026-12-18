# Operations Performance & MIS Reporting Automation

An end-to-end Operations MIS solution that consolidates operational data, validates records, analyses employee productivity and team performance, and delivers management-ready reports through Python, SQL, Google Sheets, Excel automation and Streamlit.

## Live Dashboard

[**Open the Operations Performance & MIS Dashboard**](https://operations-mis-automation-nmxsr9f2rcp2jgmtfzjmfz.streamlit.app/)

The interactive dashboard is deployed on Streamlit Community Cloud and uses the sample CSV datasets in this repository. No external MySQL server is required to explore the live dashboard.

## Dashboard Preview

<p align="center">
  <img src="assets/screenshots/management-kpi-overview.webp" alt="Operations MIS dashboard showing management KPIs, employee count, task status, completion rate, attendance rate and average turnaround time" width="98%">
</p>

<p align="center"><strong>Management KPI overview and operational summary</strong></p>

<p align="center">
  <img src="assets/screenshots/team-performance-analysis.webp" alt="Team performance dashboard showing total versus completed tasks, team target achievement and team performance details" width="98%">
</p>

<p align="center"><strong>Team task performance and target achievement analysis</strong></p>

## Business Problem

Operations teams need a reliable view of daily work, employee productivity, attendance, turnaround time and overdue tasks. When this information is spread across separate files, managers spend time consolidating reports and may miss delays or performance gaps.

This project demonstrates an end-to-end workflow for turning operational records into structured analysis and management reporting.

## Key Features

- Consolidation of employee, attendance, task, task-history and team-target datasets
- Data validation and data-quality checks for missing, duplicate and inconsistent records
- MySQL database design and SQL-based operational analysis
- Employee-level task productivity and completion analysis
- Team performance and target achievement monitoring
- Attendance tracking and attendance-rate calculation
- Task turnaround time (TAT) analysis using task status history
- Overdue open-task monitoring
- Automated Excel MIS report generation with OpenPyXL
- Google Sheets reporting integration
- Interactive Streamlit dashboard with Plotly charts and team filters

## Dashboard Analysis

- **Management KPI overview** — employee count, total tasks, completed tasks, completion rate, pending work, in-progress work, attendance rate and average TAT.
- **Team performance** — task volumes, completed tasks and target achievement by team.
- **Employee productivity** — assigned tasks, completed tasks and completion rates.
- **Attendance analysis** — present, absent and leave distribution.
- **Turnaround time** — average, minimum and maximum completion time.
- **Overdue task monitoring** — overdue open tasks with priority and employee details.

## Results on the Demonstration Dataset

| Metric | Value |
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

These values are calculated from the sample dataset included in this repository. They are not actual company or employee performance figures. Overdue-task counts are calculated dynamically using the date on which the dashboard runs.

## Technology Stack

| Area | Tools |
|---|---|
| Programming | Python |
| Data processing | Pandas, NumPy |
| Database and querying | MySQL, SQL |
| Spreadsheet reporting | Google Sheets, OpenPyXL |
| Dashboard and visualization | Streamlit, Plotly |
| Version control | Git, GitHub |

## Data Model

The solution uses five related operational datasets:

| Dataset | Description |
|---|---|
| `employees` | Employee identifiers, names, teams and employment status |
| `attendance` | Employee attendance dates and attendance status |
| `tasks` | Task assignment dates, due dates, priorities and current status |
| `task_history` | Task status transitions and timestamps used for TAT analysis |
| `team_targets` | Daily team task targets and TAT target hours |

## Project Workflow

```text
Operational CSV Files
        ↓
Data Ingestion and Validation
        ↓
MySQL Database
        ↓
SQL Analysis + Python/Pandas Processing
        ↓
Employee, Team, Attendance and TAT KPIs
        ↓
Excel and Google Sheets MIS Reports
        ↓
Streamlit + Plotly Management Dashboard
```

The deployed dashboard reads the version-controlled sample CSV files so it can run on Streamlit Community Cloud without a hosted database. The MySQL schema, connection layer and SQL analysis remain part of the local end-to-end project.

## Repository Structure

```text
operations-mis-automation/
├── app.py
├── assets/
│   └── screenshots/
│       ├── management-kpi-overview.webp
│       └── team-performance-analysis.webp
├── data/
│   └── raw/
├── reports/
├── src/
│   ├── database/
│   ├── ingestion/
│   └── reporting/
├── .env.example
├── .gitignore
└── requirements.txt
```

## Run Locally

Clone the repository:

```bash
git clone https://github.com/rishibhor326-lgt/operations-mis-automation.git
cd operations-mis-automation
```

Create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install dependencies and launch the dashboard:

```bash
pip install -r requirements.txt
streamlit run app.py
```

The dashboard runs from the sample CSV files in `data/raw/`. To run the MySQL ingestion and SQL reporting workflow, configure a local database using the example settings in `.env.example`. Keep real credentials and service-account files out of version control.

## Data Disclaimer

This repository contains simulated/sample operational data created for learning and portfolio demonstration. Names, records and calculated metrics do not represent a real organisation or its employees.

## Author

**Rishi Bhor**

[LinkedIn](https://www.linkedin.com/in/rishibhor-02a23b289) · [GitHub](https://github.com/rishibhor326-lgt)
