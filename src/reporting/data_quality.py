import pandas as pd
from sqlalchemy import text
from src.database.connection import get_engine


def run_data_quality_checks():
    engine = get_engine()
    results = []

    def check(connection, name, table, query, details):
        count = connection.execute(text(query)).scalar()
        results.append({
            "Check": name,
            "Table": table,
            "Issue Count": int(count),
            "Status": "PASS" if count == 0 else "REVIEW",
            "Details": details
        })

    with engine.connect() as connection:

        # Table row counts
        for table in [
            "employees", "attendance", "tasks",
            "task_history", "team_targets"
        ]:
            count = connection.execute(
                text(f"SELECT COUNT(*) FROM {table}")
            ).scalar()

            results.append({
                "Check": "Row Count",
                "Table": table,
                "Issue Count": 0,
                "Status": "INFO",
                "Details": f"{count} records"
            })

        # Missing values
        columns = {
            "employees": [
                "employee_id", "employee_name", "team_name",
                "joining_date", "employment_status"
            ],
            "attendance": [
                "attendance_id", "employee_id",
                "attendance_date", "attendance_status"
            ],
            "tasks": [
                "task_id", "employee_id", "assigned_date",
                "due_date", "priority", "task_status", "task_category"
            ],
            "task_history": [
                "history_id", "task_id", "previous_status",
                "new_status", "status_timestamp"
            ],
            "team_targets": [
                "target_id", "team_name", "daily_task_target",
                "tat_target_hours", "effective_date"
            ]
        }

        for table, fields in columns.items():
            for field in fields:
                check(
                    connection,
                    f"Missing: {field}",
                    table,
                    f"SELECT COUNT(*) FROM {table} WHERE {field} IS NULL",
                    f"NULL values in {field}"
                )

        # Duplicate primary IDs
        keys = {
            "employees": "employee_id",
            "attendance": "attendance_id",
            "tasks": "task_id",
            "task_history": "history_id",
            "team_targets": "target_id"
        }

        for table, key in keys.items():
            check(
                connection,
                "Duplicate Primary IDs",
                table,
                f"""SELECT COUNT(*) FROM (
                    SELECT {key} FROM {table}
                    GROUP BY {key} HAVING COUNT(*) > 1
                ) duplicates""",
                f"Duplicate groups in {key}"
            )

        # Duplicate attendance dates per employee
        check(
            connection,
            "Duplicate Employee-Date Records",
            "attendance",
            """SELECT COUNT(*) FROM (
                SELECT employee_id, attendance_date
                FROM attendance
                GROUP BY employee_id, attendance_date
                HAVING COUNT(*) > 1
            ) duplicates""",
            "Repeated employee and attendance-date combinations"
        )

        # Invalid foreign-key references
        checks = [
            (
                "Invalid Attendance Employee ID", "attendance",
                """SELECT COUNT(*) FROM attendance a
                LEFT JOIN employees e ON a.employee_id = e.employee_id
                WHERE e.employee_id IS NULL"""
            ),
            (
                "Invalid Task Employee ID", "tasks",
                """SELECT COUNT(*) FROM tasks t
                LEFT JOIN employees e ON t.employee_id = e.employee_id
                WHERE e.employee_id IS NULL"""
            ),
            (
                "Invalid Task History ID", "task_history",
                """SELECT COUNT(*) FROM task_history h
                LEFT JOIN tasks t ON h.task_id = t.task_id
                WHERE t.task_id IS NULL"""
            )
        ]

        for name, table, query in checks:
            check(connection, name, table, query, "Missing parent reference")

        # Invalid statuses
        check(
            connection, "Invalid Attendance Status", "attendance",
            """SELECT COUNT(*) FROM attendance
            WHERE attendance_status IS NOT NULL
            AND attendance_status NOT IN ('Present', 'Absent', 'Leave')""",
            "Expected: Present, Absent, Leave"
        )

        check(
            connection, "Invalid Task Status", "tasks",
            """SELECT COUNT(*) FROM tasks
            WHERE task_status IS NOT NULL
            AND task_status NOT IN ('Completed', 'In Progress', 'Pending')""",
            "Expected: Completed, In Progress, Pending"
        )

    return pd.DataFrame(results)


if __name__ == "__main__":
    report = run_data_quality_checks()
    print("\nDATA QUALITY REPORT")
    print(report.to_string(index=False))
    print("\nSTATUS SUMMARY")
    print(report["Status"].value_counts().to_string())
