from pathlib import Path
from datetime import date, datetime
from decimal import Decimal

import pandas as pd
import gspread

from google_auth_oauthlib.flow import InstalledAppFlow
from src.reporting.extract_data import extract_table_data

SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive.file"
]

PROJECT_ROOT = Path(__file__).resolve().parents[2]
CREDENTIALS_FILE = PROJECT_ROOT / "credentials" / "credentials.json"

SPREADSHEET_ID = "1wzmX6zS7QsYfSWhJLHHyNbMHPnFXlbbxSfLwad2qy6c"

TABLES = [
    "employees",
    "attendance",
    "tasks",
    "task_history",
    "team_targets"
]


def connect_google_sheets():
    flow = InstalledAppFlow.from_client_secrets_file(
        str(CREDENTIALS_FILE),
        SCOPES
    )
    credentials = flow.run_local_server(port=0)
    return gspread.authorize(credentials)


def clean_value(value):
    if pd.isna(value):
        return ""

    if hasattr(value, "item"):
        value = value.item()

    if isinstance(value, (datetime, date)):
        return value.isoformat()

    if isinstance(value, Decimal):
        return float(value)

    return value


def get_or_create_worksheet(spreadsheet, table_name):
    worksheets = spreadsheet.worksheets()

    for worksheet in worksheets:
        if worksheet.title == table_name:
            return worksheet

    if len(worksheets) == 1 and worksheets[0].title == "Sheet1":
        worksheets[0].update_title(table_name)
        return worksheets[0]

    return spreadsheet.add_worksheet(
        title=table_name,
        rows=1000,
        cols=30
    )


def upload_table(spreadsheet, table_name):
    df = extract_table_data(table_name)

    headers = df.columns.tolist()

    rows = [
        [clean_value(value) for value in row]
        for row in df.itertuples(index=False, name=None)
    ]

    values = [headers] + rows

    worksheet = get_or_create_worksheet(spreadsheet, table_name)

    worksheet.clear()
    worksheet.resize(
        rows=max(len(values), 1),
        cols=max(len(headers), 1)
    )

    worksheet.update(
        values=values,
        range_name="A1",
        value_input_option="USER_ENTERED"
    )

    print(
        f"{table_name}: {len(df)} records uploaded successfully."
    )


def main():
    client = connect_google_sheets()

    spreadsheet = client.open_by_key(SPREADSHEET_ID)

    print("Connected to:", spreadsheet.title)

    for table in TABLES:
        upload_table(spreadsheet, table)

    print("\nAll five database tables uploaded successfully!")
    print("Spreadsheet:", spreadsheet.url)


if __name__ == "__main__":
    main()
