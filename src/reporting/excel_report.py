
import os
import pandas as pd
from datetime import datetime
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

from src.reporting.extract_data import extract_table_data
from src.reporting.data_quality import run_data_quality_checks
from src.reporting.sql_analysis import (
    get_task_summary,
    get_attendance_summary,
    get_tat_summary,
    get_employee_productivity,
    get_team_performance,
    get_overdue_tasks,
)

DARK_BLUE = "17365D"
MEDIUM_BLUE = "4472C4"
LIGHT_BLUE = "D9EAF7"
WHITE = "FFFFFF"
LIGHT_GREY = "F2F2F2"
GREEN = "E2F0D9"
ORANGE = "FCE4D6"

TABLES = [
    ("Employees", "employees"),
    ("Attendance", "attendance"),
    ("Tasks", "tasks"),
    ("Task History", "task_history"),
    ("Team Targets", "team_targets"),
]


def clean_value(value):
    if pd.isna(value):
        return None
    if hasattr(value, "item"):
        return value.item()
    if isinstance(value, (pd.Timestamp, datetime)):
        return value.to_pydatetime() if isinstance(value, pd.Timestamp) else value
    return value


def find_metric(df, candidates, default=0):
    """Find a metric in either a summary column or a metric/value table."""
    if df is None or df.empty:
        return default

    normalized = {
        str(column).lower().replace("_", "").replace(" ", ""): column
        for column in df.columns
    }

    for candidate in candidates:
        key = candidate.lower().replace("_", "").replace(" ", "")
        if key in normalized:
            value = df.iloc[0][normalized[key]]
            return default if pd.isna(value) else value

    if len(df.columns) >= 2:
        first_col = df.columns[0]
        second_col = df.columns[1]
        for _, row in df.iterrows():
            label = str(row[first_col]).lower().replace("_", "").replace(" ", "")
            for candidate in candidates:
                key = candidate.lower().replace("_", "").replace(" ", "")
                if label == key:
                    return row[second_col]

    return default


def add_dataframe_sheet(workbook, sheet_name, df):
    sheet = workbook.create_sheet(sheet_name)

    if df is None or df.empty:
        sheet.append(["No records available"])
        return sheet

    sheet.append([str(column) for column in df.columns])

    for row in df.itertuples(index=False, name=None):
        sheet.append([clean_value(value) for value in row])

    format_sheet(sheet)
    return sheet


def format_sheet(sheet):
    sheet.sheet_view.showGridLines = False
    sheet.freeze_panes = "A2"
    sheet.auto_filter.ref = sheet.dimensions

    for cell in sheet[1]:
        cell.font = Font(bold=True, color=WHITE)
        cell.fill = PatternFill("solid", fgColor=DARK_BLUE)
        cell.alignment = Alignment(
            horizontal="center",
            vertical="center",
            wrap_text=True,
        )

    sheet.row_dimensions[1].height = 28

    for column_cells in sheet.columns:
        max_length = max(
            len(str(cell.value)) if cell.value is not None else 0
            for cell in column_cells
        )
        letter = get_column_letter(column_cells[0].column)
        sheet.column_dimensions[letter].width = min(max_length + 3, 32)


def style_dashboard(sheet):
    sheet.sheet_view.showGridLines = False
    sheet.merge_cells("A1:F1")

    title = sheet["A1"]
    title.font = Font(name="Arial", size=16, bold=True, color=WHITE)
    title.fill = PatternFill("solid", fgColor=DARK_BLUE)
    title.alignment = Alignment(horizontal="center", vertical="center")
    sheet.row_dimensions[1].height = 32

    for column in ["A", "B", "C", "D", "E", "F"]:
        sheet.column_dimensions[column].width = 24

    for cell in sheet[5]:
        cell.font = Font(bold=True, color=WHITE)
        cell.fill = PatternFill("solid", fgColor=MEDIUM_BLUE)
        cell.alignment = Alignment(horizontal="center")

    for row in sheet.iter_rows(min_row=6, max_col=2):
        for cell in row:
            cell.alignment = Alignment(vertical="center")
            cell.border = Border(
                bottom=Side(style="thin", color="D9E1F2")
            )

    for row in range(6, sheet.max_row + 1):
        sheet.cell(row, 2).font = Font(bold=True, size=12)
        sheet.cell(row, 2).fill = PatternFill(
            "solid", fgColor=LIGHT_BLUE
        )


def create_workbook():
    workbook = Workbook()
    dashboard = workbook.active
    dashboard.title = "Dashboard"

    # Extract raw operational data.
    raw_data = {}

    for sheet_name, table_name in TABLES:
        df = extract_table_data(table_name)
        raw_data[table_name] = df
        add_dataframe_sheet(workbook, sheet_name, df)

    # Run SQL analysis.
    task_summary = get_task_summary()
    attendance_summary = get_attendance_summary()
    tat_summary = get_tat_summary()
    employee_productivity = get_employee_productivity()
    team_performance = get_team_performance()
    overdue_tasks = get_overdue_tasks()

    # Add data quality report.
    data_quality_report = run_data_quality_checks()
    add_dataframe_sheet(
        workbook, "Data Quality", data_quality_report
    )

    # Add analytical worksheets.
    add_dataframe_sheet(
        workbook, "Attendance Analysis", attendance_summary
    )
    add_dataframe_sheet(
        workbook, "Employee Productivity", employee_productivity
    )
    add_dataframe_sheet(
        workbook, "Team Performance", team_performance
    )
    add_dataframe_sheet(
        workbook, "Overdue Tasks", overdue_tasks
    )

    # Prepare dashboard KPIs.
    total_tasks = find_metric(
        task_summary, ["total_tasks", "total_task", "task_count"]
    )
    completed_tasks = find_metric(
        task_summary, ["completed_tasks", "completed", "total_completed"]
    )
    pending_tasks = find_metric(
        task_summary, ["pending_tasks", "pending", "total_pending"]
    )
    in_progress_tasks = find_metric(
        task_summary, ["in_progress_tasks", "in_progress"]
    )

    # Fall back to raw task data if summary fields differ.
    tasks_df = raw_data["tasks"]
    if total_tasks == 0 and not tasks_df.empty:
        total_tasks = len(tasks_df)

    if not tasks_df.empty:
        status_column = next(
            (
                col for col in tasks_df.columns
                if str(col).lower().replace("_", "") in
                ["taskstatus", "status"]
            ),
            None,
        )

        if status_column:
            statuses = tasks_df[status_column].astype(str).str.lower()
            completed_tasks = int(statuses.eq("completed").sum())
            pending_tasks = int(statuses.eq("pending").sum())
            in_progress_tasks = int(
                statuses.isin(["in progress", "in_progress"]).sum()
            )

    completion_rate = (
        completed_tasks / total_tasks if total_tasks else 0
    )

    attendance_rate = find_metric(
        attendance_summary,
        ["attendance_rate", "attendance_percentage", "present_percentage"],
    )

    if attendance_rate > 1:
        attendance_rate = attendance_rate / 100

    tat_average = find_metric(
        tat_summary,
        ["avg_tat_days", "average_tat_days", "average_tat", "avg_tat"],
    )

    total_employees = len(raw_data["employees"])
    overdue_count = len(overdue_tasks)

    # Dashboard layout.
    dashboard["A1"] = "OPERATIONS MIS AUTOMATION REPORT"
    dashboard["A3"] = "Report Generated:"
    dashboard["B3"] = datetime.now().strftime("%d-%m-%Y %H:%M")

    dashboard["A5"] = "KPI"
    dashboard["B5"] = "Value"

    kpis = [
        ("Total Employees", total_employees),
        ("Total Tasks", total_tasks),
        ("Completed Tasks", completed_tasks),
        ("Pending Tasks", pending_tasks),
        ("In Progress Tasks", in_progress_tasks),
        ("Task Completion Rate", completion_rate),
        ("Attendance Rate", attendance_rate),
        ("Average TAT (Days)", tat_average),
        ("Overdue Open Tasks", overdue_count),
    ]

    for row_number, (label, value) in enumerate(kpis, start=6):
        dashboard.cell(row_number, 1, label)
        dashboard.cell(row_number, 2, clean_value(value))

    dashboard["B11"].number_format = "0.00%"
    dashboard["B12"].number_format = "0.00%"
    dashboard["B13"].number_format = "0.00"

    style_dashboard(dashboard)

    # Add report notes.
    notes_row = dashboard.max_row + 2
    dashboard.cell(notes_row, 1, "Report Notes")
    dashboard.cell(notes_row, 1).font = Font(
        bold=True, color=WHITE
    )
    dashboard.cell(notes_row, 1).fill = PatternFill(
        "solid", fgColor=DARK_BLUE
    )
    dashboard.cell(
        notes_row + 1, 1,
        "Operational dataset used for MIS reporting and analysis."
    )
    dashboard.merge_cells(
        start_row=notes_row + 1,
        start_column=1,
        end_row=notes_row + 1,
        end_column=4,
    )

    return workbook


def save_report():
    try:
        workbook = create_workbook()

        os.makedirs("reports", exist_ok=True)

        filename = (
            "reports/Operations_MIS_Report_"
            + datetime.now().strftime("%Y%m%d_%H%M%S")
            + ".xlsx"
        )

        workbook.save(filename)

        print("\nExcel report generated successfully!")
        print("File:", filename)
        print("Worksheets:", workbook.sheetnames)

        return filename

    except Exception as error:
        print("\nError generating Excel report:")
        print(error)
        raise


if __name__ == "__main__":
    save_report()

