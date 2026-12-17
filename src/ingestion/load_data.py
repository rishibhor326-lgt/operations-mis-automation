import pandas as pd
from pathlib import Path
from sqlalchemy import inspect, text

from src.database.connection import get_engine


def load_csv_data():
    data_folder = Path("data/raw")
    engine = get_engine()

    # Load order respects database relationships
    datasets = [
        ("employees", "employees.csv"),
        ("team_targets", "team_targets.csv"),
        ("attendance", "attendance.csv"),
        ("tasks", "tasks.csv"),
        ("task_history", "task_history.csv"),
    ]

    try:
        with engine.begin() as connection:

            inspector = inspect(connection)

            # Check all tables are empty before importing anything
            for table_name, _ in datasets:
                count = connection.execute(
                    text(f"SELECT COUNT(*) FROM `{table_name}`")
                ).scalar()

                if count > 0:
                    raise ValueError(
                        f"Table '{table_name}' is not empty. "
                        "Import stopped to prevent duplicate records."
                    )

            # Validate CSV columns against MySQL table columns
            for table_name, file_name in datasets:
                df = pd.read_csv(data_folder / file_name)

                database_columns = {
                    column["name"]
                    for column in inspector.get_columns(table_name)
                }

                if set(df.columns) != database_columns:
                    raise ValueError(
                        f"Column mismatch in {file_name}. "
                        f"CSV: {list(df.columns)} | "
                        f"Database: {sorted(database_columns)}"
                    )

                # Import records
                df.to_sql(
                    name=table_name,
                    con=connection,
                    if_exists="append",
                    index=False,
                    method="multi"
                )

                print(f"{table_name}: {len(df)} records imported")

        print("\nAll five datasets loaded successfully!")

    except Exception as error:
        print("\nDATA LOADING FAILED")
        print(error)


if __name__ == "__main__":
    load_csv_data()