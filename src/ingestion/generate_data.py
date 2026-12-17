
import pandas as pd
import numpy as np
from pathlib import Path

# ==========================================
# SETUP
# ==========================================

# Reproducible simulated data
rng = np.random.default_rng(42)

# Create output directory
output_dir = Path("data/raw")
output_dir.mkdir(parents=True, exist_ok=True)

# Reporting period
start_date = "2026-08-15"
end_date = "2026-11-12"


# ==========================================
# 1. GENERATE EMPLOYEE DATA
# ==========================================

employees = pd.DataFrame({
    "employee_id": range(1, 31),

    "employee_name": [
        f"Employee {i:03d}" for i in range(1, 31)
    ],

    "team_name": (
        ["Team A"] * 10 +
        ["Team B"] * 10 +
        ["Team C"] * 10
    ),

    "joining_date": rng.choice(
        pd.date_range("2024-01-01", "2026-09-30"),
        size=30,
        replace=False
    ),

    "employment_status": ["Active"] * 30
})

employees["joining_date"] = pd.to_datetime(
    employees["joining_date"]
)

employees.to_csv(
    output_dir / "employees.csv",
    index=False
)

print("EMPLOYEE DATA CREATED")
print("Total employees:", len(employees))
print(employees.groupby("team_name").size())
print("Saved to:", output_dir / "employees.csv")


# ==========================================
# 2. GENERATE ATTENDANCE DATA
# ==========================================

# Monday to Friday only.
# Public holidays are not modelled.

working_days = pd.bdate_range(
    start=start_date,
    end=end_date
)

attendance_records = []

for _, employee in employees.iterrows():

    employee_days = working_days[
        working_days >= employee["joining_date"]
    ]

    for date in employee_days:

        status = rng.choice(
            ["Present", "Absent", "Leave"],
            p=[0.88, 0.07, 0.05]
        )

        attendance_records.append({
            "employee_id": employee["employee_id"],
            "attendance_date": date,
            "attendance_status": status
        })

attendance = pd.DataFrame(attendance_records)

attendance.insert(
    0,
    "attendance_id",
    range(1, len(attendance) + 1)
)

attendance.to_csv(
    output_dir / "attendance.csv",
    index=False
)

print("\nATTENDANCE DATA CREATED")
print("Total attendance records:", len(attendance))
print(attendance["attendance_status"].value_counts())
print("Saved to:", output_dir / "attendance.csv")


# ==========================================
# 3. GENERATE TASK DATA
# ==========================================

task_records = []

task_categories = [
    "Data Entry",
    "Document Verification",
    "Quality Check",
    "Report Preparation",
    "Customer Support"
]

# Keep enough working days after assignment
# so every task due date stays within the reporting period.

last_assignment_date = working_days[-6]

for _, employee in employees.iterrows():

    # Generate between 10 and 18 tasks per employee
    number_of_tasks = int(rng.integers(10, 19))

    # Only allow task assignments after joining date
    eligible_days = working_days[
        (working_days >= employee["joining_date"]) &
        (working_days <= last_assignment_date)
    ]

    for _ in range(number_of_tasks):

        assigned_date = pd.Timestamp(
            rng.choice(eligible_days)
        )

        # Due date between 1 and 5 working days later
        due_days = int(rng.integers(1, 6))

        due_date = (
            assigned_date +
            pd.offsets.BDay(due_days)
        )

        priority = rng.choice(
            ["Low", "Medium", "High"],
            p=[0.30, 0.45, 0.25]
        )

        task_status = rng.choice(
            ["Completed", "In Progress", "Pending"],
            p=[0.70, 0.20, 0.10]
        )

        task_category = rng.choice(
            task_categories
        )

        task_records.append({
            "employee_id": employee["employee_id"],
            "assigned_date": assigned_date,
            "due_date": due_date,
            "priority": priority,
            "task_status": task_status,
            "task_category": task_category
        })

tasks = pd.DataFrame(task_records)

tasks.insert(
    0,
    "task_id",
    range(1, len(tasks) + 1)
)

tasks.to_csv(
    output_dir / "tasks.csv",
    index=False
)

print("\nTASK DATA CREATED")
print("Total tasks:", len(tasks))

print("\nTask status distribution:")
print(tasks["task_status"].value_counts())

print("\nTask priority distribution:")
print(tasks["priority"].value_counts())

print("Saved to:", output_dir / "tasks.csv")


# ==========================================
# 4. GENERATE TASK HISTORY DATA
# ==========================================

history_records = []
history_id = 1

for _, task in tasks.iterrows():

    if task["task_status"] == "Completed":
        previous_status = "In Progress"
        new_status = "Completed"

    elif task["task_status"] == "In Progress":
        previous_status = "Pending"
        new_status = "In Progress"

    else:
        continue

    history_records.append({
        "history_id": history_id,
        "task_id": task["task_id"],
        "previous_status": previous_status,
        "new_status": new_status,
        "status_timestamp": (
            task["assigned_date"] + pd.Timedelta(days=1)
        )
    })

    history_id += 1

history = pd.DataFrame(
    history_records,
    columns=[
        "history_id",
        "task_id",
        "previous_status",
        "new_status",
        "status_timestamp"
    ]
)

history.to_csv(
    output_dir / "task_history.csv",
    index=False
)

print("\nTASK HISTORY DATA CREATED")
print("Total history records:", len(history))
print("Saved to:", output_dir / "task_history.csv")


# ==========================================
# 5. GENERATE TEAM TARGET DATA
# ==========================================

targets = pd.DataFrame([
    {
        "target_id": 1,
        "team_name": "Team A",
        "daily_task_target": 12,
        "tat_target_hours": 24.00,
        "effective_date": "2026-08-15"
    },
    {
        "target_id": 2,
        "team_name": "Team B",
        "daily_task_target": 12,
        "tat_target_hours": 24.00,
        "effective_date": "2026-08-15"
    },
    {
        "target_id": 3,
        "team_name": "Team C",
        "daily_task_target": 12,
        "tat_target_hours": 24.00,
        "effective_date": "2026-08-15"
    }
])

targets.to_csv(
    output_dir / "team_targets.csv",
    index=False
)

print("\nTEAM TARGET DATA CREATED")
print("Total team targets:", len(targets))
print("Saved to:", output_dir / "team_targets.csv")


# ==========================================
# FINAL SUMMARY
# ==========================================

print("\n========================================")
print("ALL FIVE SIMULATED DATASETS CREATED")
print("========================================")

print("Employees:", len(employees))
print("Attendance records:", len(attendance))
print("Tasks:", len(tasks))
print("Task history records:", len(history))
print("Team targets:", len(targets))

print("\nAll CSV files saved in:", output_dir)
