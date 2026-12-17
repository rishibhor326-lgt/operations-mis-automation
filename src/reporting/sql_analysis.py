
import pandas as pd

from sqlalchemy import text

from src.database.connection import get_engine


def run_query(query):

    engine = get_engine()

    with engine.connect() as connection:

        return pd.read_sql(text(query), connection)


# 1. Turnaround Time Summary

def get_tat_summary():

    return run_query("""

        SELECT

            COUNT(*) AS completed_tasks,

            ROUND(AVG(DATEDIFF(
                h.status_timestamp, t.assigned_date
            )), 2) AS average_tat_days,

            MIN(DATEDIFF(
                h.status_timestamp, t.assigned_date
            )) AS minimum_tat_days,

            MAX(DATEDIFF(
                h.status_timestamp, t.assigned_date
            )) AS maximum_tat_days

        FROM tasks t

        INNER JOIN task_history h
            ON t.task_id = h.task_id

        WHERE h.new_status = 'Completed'

    """)


# 2. Overall Task Summary

def get_task_summary():

    return run_query("""

        SELECT

            COUNT(*) AS total_tasks,

            SUM(task_status = 'Completed') AS completed_tasks,

            SUM(task_status = 'Pending') AS pending_tasks,

            SUM(task_status = 'In Progress') AS in_progress_tasks,

            ROUND(
                100.0 * SUM(task_status = 'Completed')
                / NULLIF(COUNT(*), 0), 2
            ) AS completion_rate

        FROM tasks

    """)


# 3. Employee Productivity

def get_employee_productivity():

    return run_query("""

        SELECT

            e.employee_id,

            e.employee_name,

            e.team_name,

            COUNT(t.task_id) AS assigned_tasks,

            SUM(t.task_status = 'Completed') AS completed_tasks,

            SUM(t.task_status = 'Pending') AS pending_tasks,

            SUM(t.task_status = 'In Progress') AS in_progress_tasks,

            ROUND(
                100.0 * SUM(t.task_status = 'Completed')
                / NULLIF(COUNT(t.task_id), 0), 2
            ) AS completion_rate

        FROM employees e

        LEFT JOIN tasks t
            ON e.employee_id = t.employee_id

        GROUP BY
            e.employee_id, e.employee_name, e.team_name

        ORDER BY completed_tasks DESC

    """)


# 4. Team Target Achievement

def get_team_performance():

    return run_query("""

        WITH attendance_days AS (

            SELECT

                e.team_name,

                COUNT(DISTINCT a.attendance_date)
                    AS working_days

            FROM employees e

            INNER JOIN attendance a
                ON e.employee_id = a.employee_id

            WHERE a.attendance_date
                BETWEEN '2026-08-17' AND '2026-11-05'

            GROUP BY e.team_name

        ),

        task_counts AS (

            SELECT

                e.team_name,

                COUNT(*) AS total_tasks,

                SUM(t.task_status = 'Completed')
                    AS completed_tasks

            FROM employees e

            INNER JOIN tasks t
                ON e.employee_id = t.employee_id

            WHERE t.assigned_date
                BETWEEN '2026-08-17'
                AND '2026-11-05 23:59:59'

            GROUP BY e.team_name

        )

        SELECT

            tc.team_name,

            ad.working_days,

            tt.daily_task_target,

            tc.total_tasks,

            tc.completed_tasks,

            ad.working_days * tt.daily_task_target
                AS total_target,

            ROUND(
                100.0 * tc.completed_tasks
                / NULLIF(
                    ad.working_days * tt.daily_task_target,
                    0
                ), 2
            ) AS target_achievement_pct

        FROM task_counts tc

        INNER JOIN attendance_days ad
            ON tc.team_name = ad.team_name

        INNER JOIN team_targets tt
            ON tc.team_name = tt.team_name

        ORDER BY tc.team_name

    """)


# 5. Attendance Summary

def get_attendance_summary():

    return run_query("""

        SELECT

            COUNT(*) AS total_attendance_records,

            SUM(attendance_status = 'Present') AS present_days,

            SUM(attendance_status = 'Absent') AS absent_days,

            SUM(attendance_status = 'Leave') AS leave_days,

            ROUND(
                100.0 * SUM(attendance_status = 'Present')
                / NULLIF(
                    SUM(attendance_status IN ('Present', 'Absent')), 0
                ), 2
            ) AS attendance_rate

        FROM attendance

    """)


# 6. Overdue Tasks

def get_overdue_tasks():

    return run_query("""

        SELECT

            t.task_id,

            e.employee_name,

            e.team_name,

            t.assigned_date,

            t.due_date,

            t.priority,

            t.task_status,

            DATEDIFF(CURDATE(), DATE(t.due_date))
                AS overdue_days

        FROM tasks t

        INNER JOIN employees e
            ON t.employee_id = e.employee_id

        WHERE t.task_status != 'Completed'
          AND DATE(t.due_date) < CURDATE()

        ORDER BY t.due_date ASC

    """)

