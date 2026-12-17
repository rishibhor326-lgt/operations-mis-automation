
import streamlit as st
import pandas as pd
import plotly.express as px

from src.reporting.csv_analysis import (
    get_task_summary,
    get_attendance_summary,
    get_tat_summary,
    get_employee_productivity,
    get_team_performance,
    get_overdue_tasks,
)


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Operations MIS Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.title("📊 Operations Performance & MIS Dashboard")

st.caption(
    "Management reporting | Employee productivity | "
    "Attendance | Team performance | Operational monitoring"
)


# --------------------------------------------------
# LOAD DATA FROM MYSQL
# --------------------------------------------------

@st.cache_data(ttl=300)
def load_data():

    return {
        "tasks": get_task_summary(),
        "attendance": get_attendance_summary(),
        "tat": get_tat_summary(),
        "employees": get_employee_productivity(),
        "teams": get_team_performance(),
        "overdue": get_overdue_tasks(),
    }


# --------------------------------------------------
# HELPER FUNCTION
# --------------------------------------------------

def get_metric(df, column, default=0):

    if df is None or df.empty:
        return default

    if column not in df.columns:
        return default

    value = df.iloc[0][column]

    if pd.isna(value):
        return default

    return value


# --------------------------------------------------
# MAIN DASHBOARD
# --------------------------------------------------

try:

    data = load_data()

    tasks = data["tasks"]
    attendance = data["attendance"]
    tat = data["tat"]
    employees = data["employees"]
    teams = data["teams"]
    overdue = data["overdue"]


    # --------------------------------------------------
    # KPI CALCULATIONS
    # --------------------------------------------------

    total_tasks = get_metric(tasks, "total_tasks")
    completed = get_metric(tasks, "completed_tasks")
    pending = get_metric(tasks, "pending_tasks")
    in_progress = get_metric(tasks, "in_progress_tasks")

    completion_rate = (
        completed / total_tasks * 100
        if total_tasks else 0
    )

    attendance_rate = get_metric(
        attendance,
        "attendance_rate"
    )

    avg_tat = get_metric(
        tat,
        "average_tat_days"
    )

    total_employees = len(employees)
    overdue_count = len(overdue)


    # --------------------------------------------------
    # SIDEBAR FILTERS
    # --------------------------------------------------

    st.sidebar.title("⚙️ Dashboard Filters")

    st.sidebar.caption(
        "Use these filters to explore operational performance."
    )

    if not teams.empty and "team_name" in teams.columns:

        available_teams = sorted(
            teams["team_name"].dropna().unique().tolist()
        )

        selected_teams = st.sidebar.multiselect(
            "Select Teams",
            available_teams,
            default=available_teams,
        )

        filtered_teams = teams[
            teams["team_name"].isin(selected_teams)
        ]

    else:

        selected_teams = []
        filtered_teams = teams


    if not employees.empty and "team_name" in employees.columns:

        filtered_employees = employees[
            employees["team_name"].isin(selected_teams)
        ]

    else:

        filtered_employees = employees


    if not overdue.empty and "team_name" in overdue.columns:

        filtered_overdue = overdue[
            overdue["team_name"].isin(selected_teams)
        ]

    else:

        filtered_overdue = overdue


    # --------------------------------------------------
    # MANAGEMENT KPI OVERVIEW
    # --------------------------------------------------

    st.header("Management KPI Overview")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Total Employees",
        f"{total_employees:,}"
    )

    col2.metric(
        "Total Tasks",
        f"{total_tasks:,.0f}"
    )

    col3.metric(
        "Completed Tasks",
        f"{completed:,.0f}"
    )

    col4.metric(
        "Completion Rate",
        f"{completion_rate:.2f}%"
    )


    col5, col6, col7, col8 = st.columns(4)

    col5.metric(
        "Pending Tasks",
        f"{pending:,.0f}"
    )

    col6.metric(
        "In Progress",
        f"{in_progress:,.0f}"
    )

    col7.metric(
        "Attendance Rate",
        f"{attendance_rate:.2f}%"
    )

    col8.metric(
        "Average TAT",
        f"{avg_tat:.2f} Days"
    )


    st.divider()


    # --------------------------------------------------
    # TEAM PERFORMANCE
    # --------------------------------------------------

    st.header("Team Performance Analysis")

    if not filtered_teams.empty:

        col1, col2 = st.columns(2)

        with col1:

            task_chart = px.bar(
                filtered_teams,
                x="team_name",
                y=[
                    "total_tasks",
                    "completed_tasks"
                ],
                barmode="group",
                title="Total Tasks vs Completed Tasks",
                labels={
                    "team_name": "Team",
                    "value": "Number of Tasks",
                    "variable": "Metric",
                },
                text_auto=True,
            )

            task_chart.update_layout(
                legend_title="Task Category",
                xaxis_title="Team",
                yaxis_title="Number of Tasks",
            )

            st.plotly_chart(
                task_chart,
                width="stretch"
            )


        with col2:

            achievement_chart = px.bar(
                filtered_teams,
                x="team_name",
                y="target_achievement_pct",
                text="target_achievement_pct",
                title="Team Target Achievement",
                labels={
                    "team_name": "Team",
                    "target_achievement_pct": "Achievement (%)",
                },
            )

            achievement_chart.update_traces(
                texttemplate="%{text:.2f}%",
                textposition="outside",
            )

            achievement_chart.update_layout(
                xaxis_title="Team",
                yaxis_title="Achievement (%)",
            )

            st.plotly_chart(
                achievement_chart,
                width="stretch"
            )


        st.subheader("Team Performance Details")

        st.dataframe(
            filtered_teams,
            width="stretch",
            hide_index=True,
        )

    else:

        st.info("No team records available.")


    st.divider()


    # --------------------------------------------------
    # EMPLOYEE PRODUCTIVITY
    # --------------------------------------------------

    st.header("Employee Productivity Analysis")

    if not filtered_employees.empty:

        col1, col2 = st.columns(2)

        if "completed_tasks" in filtered_employees.columns:

            top_employees = filtered_employees.nlargest(
                10,
                "completed_tasks"
            )

            with col1:

                productivity_chart = px.bar(
                    top_employees,
                    x="employee_name",
                    y="completed_tasks",
                    color="team_name",
                    title="Top 10 Employees by Completed Tasks",
                    labels={
                        "employee_name": "Employee",
                        "completed_tasks": "Completed Tasks",
                    },
                )

                productivity_chart.update_layout(
                    xaxis_title="Employee",
                    yaxis_title="Completed Tasks",
                )

                st.plotly_chart(
                    productivity_chart,
                    width="stretch"
                )


        if "completion_rate" in filtered_employees.columns:

            top_completion = filtered_employees.nlargest(
                10,
                "completion_rate"
            )

            with col2:

                completion_chart = px.bar(
                    top_completion,
                    x="employee_name",
                    y="completion_rate",
                    color="team_name",
                    title="Top 10 Employees by Completion Rate",
                    labels={
                        "employee_name": "Employee",
                        "completion_rate": "Completion Rate (%)",
                    },
                )

                completion_chart.update_layout(
                    xaxis_title="Employee",
                    yaxis_title="Completion Rate (%)",
                )

                st.plotly_chart(
                    completion_chart,
                    width="stretch"
                )


        st.subheader("Employee Productivity Details")

        st.dataframe(
            filtered_employees,
            width="stretch",
            hide_index=True,
        )

    else:

        st.info("No employee records available.")


    st.divider()


    # --------------------------------------------------
    # ATTENDANCE ANALYSIS
    # --------------------------------------------------

    st.header("Attendance Analysis")

    present = get_metric(
        attendance,
        "present_days"
    )

    absent = get_metric(
        attendance,
        "absent_days"
    )

    leave = get_metric(
        attendance,
        "leave_days"
    )

    total_attendance = get_metric(
        attendance,
        "total_attendance_records"
    )


    col1, col2 = st.columns(2)

    with col1:

        attendance_chart = px.pie(
            names=[
                "Present",
                "Absent",
                "Leave",
            ],
            values=[
                present,
                absent,
                leave,
            ],
            title="Attendance Distribution",
            hole=0.45,
        )

        st.plotly_chart(
            attendance_chart,
            width="stretch"
        )


    with col2:

        st.subheader("Attendance Summary")

        st.metric(
            "Total Attendance Records",
            f"{total_attendance:,.0f}"
        )

        st.metric(
            "Present Days",
            f"{present:,.0f}"
        )

        st.metric(
            "Absent Days",
            f"{absent:,.0f}"
        )

        st.metric(
            "Leave Days",
            f"{leave:,.0f}"
        )


    st.divider()


    # --------------------------------------------------
    # TURNAROUND TIME ANALYSIS
    # --------------------------------------------------

    st.header("Turnaround Time (TAT) Analysis")

    min_tat = get_metric(
        tat,
        "minimum_tat_days"
    )

    max_tat = get_metric(
        tat,
        "maximum_tat_days"
    )

    completed_tat = get_metric(
        tat,
        "completed_tasks"
    )


    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Average TAT",
        f"{avg_tat:.2f} Days"
    )

    col2.metric(
        "Minimum TAT",
        f"{min_tat:.2f} Days"
    )

    col3.metric(
        "Maximum TAT",
        f"{max_tat:.2f} Days"
    )

    st.caption(
        f"TAT calculated from {completed_tat:,.0f} completed tasks."
    )


    st.divider()


    # --------------------------------------------------
    # OVERDUE TASK MONITORING
    # --------------------------------------------------

    st.header("Overdue Task Monitoring")

    st.metric(
        "Total Overdue Open Tasks",
        f"{len(filtered_overdue):,}"
    )


    if not filtered_overdue.empty:

        if "priority" in filtered_overdue.columns:

            priorities = sorted(
                filtered_overdue["priority"]
                .dropna()
                .unique()
                .tolist()
            )

            selected_priorities = st.sidebar.multiselect(
                "Filter Overdue Priority",
                priorities,
                default=priorities,
            )

            filtered_overdue = filtered_overdue[
                filtered_overdue["priority"].isin(
                    selected_priorities
                )
            ]


            priority_chart = px.bar(
                filtered_overdue.groupby(
                    "priority"
                ).size().reset_index(name="task_count"),
                x="priority",
                y="task_count",
                color="priority",
                title="Overdue Tasks by Priority",
                labels={
                    "priority": "Priority",
                    "task_count": "Number of Tasks",
                },
            )

            st.plotly_chart(
                priority_chart,
                width="stretch"
            )


        st.subheader("Overdue Task Details")

        st.dataframe(
            filtered_overdue,
            width="stretch",
            hide_index=True,
        )

    else:

        st.success("No overdue tasks found for the selected filters.")


    # --------------------------------------------------
    # FOOTER
    # --------------------------------------------------

    st.divider()

    st.caption(
        "Operations Performance & MIS Reporting Automation System"
    )

    st.caption(
        "Data Source: Repository CSV files | Visualization: Streamlit & Plotly | "
        "Refresh Interval: 5 Minutes"
    )

    st.caption(
        "Note: Dataset contains simulated operational data."
    )


# --------------------------------------------------
# ERROR HANDLING
# --------------------------------------------------

except Exception as error:

    st.error("Unable to load the MIS dashboard.")

    st.exception(error)

    st.info(
        "Verify CSV files in data/raw/, Python dependencies, "
        "and CSV analysis functions."
    )

