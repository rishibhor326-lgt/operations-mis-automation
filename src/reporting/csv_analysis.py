from pathlib import Path
import pandas as pd

DATA_DIR = Path(__file__).resolve().parents[2] / "data" / "raw"


def load_tables():
    return {
        name: pd.read_csv(DATA_DIR / f"{name}.csv")
        for name in [
            "employees", "attendance", "tasks",
            "task_history", "team_targets",
        ]
    }


def get_task_summary():
    tasks = load_tables()["tasks"]
    return pd.DataFrame([{
        "total_tasks": len(tasks),
        "completed_tasks": (tasks["task_status"] == "Completed").sum(),
        "pending_tasks": (tasks["task_status"] == "Pending").sum(),
        "in_progress_tasks": (tasks["task_status"] == "In Progress").sum(),
        "completion_rate": round((tasks["task_status"] == "Completed").mean() * 100, 2),
    }])


def get_attendance_summary():
    attendance = load_tables()["attendance"]
    present = (attendance["attendance_status"] == "Present").sum()
    absent = (attendance["attendance_status"] == "Absent").sum()
    leave = (attendance["attendance_status"] == "Leave").sum()
    return pd.DataFrame([{
        "total_attendance_records": len(attendance),
        "present_days": present,
        "absent_days": absent,
        "leave_days": leave,
        "attendance_rate": round(present / (present + absent) * 100, 2) if present + absent else 0,
    }])


def get_tat_summary():
    tables = load_tables()
    completed = tables["task_history"].query("new_status == 'Completed'").merge(
        tables["tasks"][["task_id", "assigned_date"]], on="task_id", how="inner"
    )
    if completed.empty:
        return pd.DataFrame([{
            "completed_tasks": 0, "average_tat_days": 0,
            "minimum_tat_days": 0, "maximum_tat_days": 0,
        }])
    tat = (
        pd.to_datetime(completed["status_timestamp"]).dt.normalize()
        - pd.to_datetime(completed["assigned_date"]).dt.normalize()
    ).dt.days
    return pd.DataFrame([{
        "completed_tasks": len(tat),
        "average_tat_days": round(tat.mean(), 2),
        "minimum_tat_days": tat.min(),
        "maximum_tat_days": tat.max(),
    }])


def get_employee_productivity():
    tables = load_tables()
    counts = tables["tasks"].groupby("employee_id").agg(
        assigned_tasks=("task_id", "count"),
        completed_tasks=("task_status", lambda s: (s == "Completed").sum()),
        pending_tasks=("task_status", lambda s: (s == "Pending").sum()),
        in_progress_tasks=("task_status", lambda s: (s == "In Progress").sum()),
    ).reset_index()
    result = tables["employees"][["employee_id", "employee_name", "team_name"]].merge(
        counts, on="employee_id", how="left"
    )
    count_cols = ["assigned_tasks", "completed_tasks", "pending_tasks", "in_progress_tasks"]
    result[count_cols] = result[count_cols].fillna(0).astype(int)
    result["completion_rate"] = (
        result["completed_tasks"] / result["assigned_tasks"].replace(0, pd.NA) * 100
    ).fillna(0).round(2)
    return result.sort_values("completed_tasks", ascending=False)


def get_team_performance():
    tables = load_tables()
    start, end = pd.Timestamp("2026-08-17"), pd.Timestamp("2026-11-05")

    attendance = tables["attendance"].merge(
        tables["employees"][["employee_id", "team_name"]],
        on="employee_id", how="inner"
    )
    attendance["attendance_date"] = pd.to_datetime(attendance["attendance_date"])
    attendance = attendance[attendance["attendance_date"].between(start, end)]
    working_days = attendance.groupby("team_name")["attendance_date"].nunique().rename("working_days")

    tasks = tables["tasks"].merge(
        tables["employees"][["employee_id", "team_name"]],
        on="employee_id", how="inner"
    )
    tasks["assigned_date"] = pd.to_datetime(tasks["assigned_date"])
    tasks = tasks[tasks["assigned_date"].between(start, end)]
    task_counts = tasks.groupby("team_name").agg(
        total_tasks=("task_id", "count"),
        completed_tasks=("task_status", lambda s: (s == "Completed").sum()),
    )

    result = task_counts.join(working_days, how="inner").reset_index().merge(
        tables["team_targets"][["team_name", "daily_task_target"]],
        on="team_name", how="inner"
    )
    result["total_target"] = result["working_days"] * result["daily_task_target"]
    result["target_achievement_pct"] = (
        result["completed_tasks"] / result["total_target"].replace(0, pd.NA) * 100
    ).fillna(0).round(2)
    return result.sort_values("team_name")


def get_overdue_tasks():
    tables = load_tables()
    tasks = tables["tasks"].merge(
        tables["employees"][["employee_id", "employee_name", "team_name"]],
        on="employee_id", how="inner"
    )
    tasks["due_date"] = pd.to_datetime(tasks["due_date"])
    today = pd.Timestamp.today().normalize()
    overdue = tasks[
        (tasks["task_status"] != "Completed") & (tasks["due_date"] < today)
    ].copy()
    overdue["overdue_days"] = (today - overdue["due_date"]).dt.days
    return overdue[[
        "task_id", "employee_name", "team_name", "assigned_date",
        "due_date", "priority", "task_status", "overdue_days",
    ]].sort_values("due_date")
