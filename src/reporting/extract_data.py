
import pandas as pd

from sqlalchemy import text
from src.database.connection import get_engine


def extract_table_data(table_name):

    engine = get_engine()

    allowed_tables = [
        "employees",
        "attendance",
        "tasks",
        "task_history",
        "team_targets"
    ]

    if table_name not in allowed_tables:
        raise ValueError("Invalid table name")

    query = text(f"SELECT * FROM `{table_name}`")

    with engine.connect() as connection:
        df = pd.read_sql(query, connection)

    return df

