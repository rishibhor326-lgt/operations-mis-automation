# Operations MIS Reporting Automation System

An end-to-end Operations MIS project built using Python, MySQL,
Pandas, Google Sheets, Excel automation and Streamlit.

## Project Overview

This project automates operational reporting and helps management
monitor employee productivity, attendance, task completion,
turnaround time and team performance.

## Technology Stack

- Python
- MySQL
- SQL
- Pandas and NumPy
- Streamlit
- Plotly
- Google Sheets API
- OpenPyXL
- Git and GitHub

## Key Features

- Automated data ingestion and consolidation
- Data cleaning and validation
- Missing-value and duplicate checks
- Employee productivity analysis
- Attendance monitoring
- Task completion and pending-work tracking
- Turnaround Time (TAT) analysis
- Team performance and target comparison
- Automated Excel MIS report generation
- Interactive Streamlit dashboard
- KPI visualizations and management insights

## Project Structure

- app.py — Streamlit dashboard
- data/raw/ — Source datasets
- src/database/ — Database connection
- src/ingestion/ — Data ingestion and validation
- src/reporting/ — Reporting and analysis modules
- reports/ — Generated MIS reports

## Setup

1. Clone the repository.
2. Create a virtual environment.
3. Install dependencies:

   pip install -r requirements.txt

4. Create a MySQL database named operations_mis.
5. Copy .env.example to .env and configure database credentials.
6. Run the dashboard:

   streamlit run app.py

## Data Note

This project uses sample operational data for demonstration
and portfolio purposes. Reported metrics represent this dataset,
not actual company performance.

## Author

Rishi Bhor

[LinkedIn](https://www.linkedin.com/in/rishi-bhor-02a23b289)

[GitHub](https://github.com/rishibhor326-lgt)
