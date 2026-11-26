import glob
import json
import os
import sys

import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine, text

# Parent tables first, because child tables have foreign keys to them
LOAD_ORDER = ["departments", "categories", "products", "customers", "orders", "order_items"]


def get_engine():
    # Build the database connection from environment variables
    load_dotenv()
    names = ["DB_HOST", "DB_PORT", "DB_NAME", "DB_USER", "DB_PASSWORD"]
    missing = [n for n in names if not os.environ.get(n)]
    if missing:
        raise EnvironmentError(f"Missing environment variables: {', '.join(missing)}")

    url = (
        f"postgresql+psycopg://{os.environ['DB_USER']}:{os.environ['DB_PASSWORD']}"
        f"@{os.environ['DB_HOST']}:{os.environ['DB_PORT']}/{os.environ['DB_NAME']}"
    )
    return create_engine(url)


def create_tables(engine, sql_file):
    # Run sql/create_tables.sql (drops and recreates all tables)
    with open(sql_file) as f:
        statements = f.read().split(";")
    with engine.begin() as connection:  # one transaction: all or nothing
        for statement in statements:
            if statement.strip():
                connection.execute(text(statement))


def get_columns(schemas_file, table_name):
    # Column names of one table from schemas.json, in the right order
    with open(schemas_file) as f:
        schemas = json.load(f)
    details = sorted(schemas[table_name], key=lambda c: c["column_position"])
    return [c["column_name"] for c in details]


def read_table_files(data_dir, schemas_file, table_name):
    # The CSV files have no header row, so column names come from schemas.json
    files = sorted(glob.glob(f"{data_dir}/{table_name}/part-*"))
    if len(files) == 0:
        raise FileNotFoundError(f"No CSV files found in {data_dir}/{table_name}")
    columns = get_columns(schemas_file, table_name)

    frames = [pd.read_csv(file, header=None, names=columns) for file in files]
    df = pd.concat(frames, ignore_index=True)
    if table_name == "orders":
        df["order_date"] = pd.to_datetime(df["order_date"])
    return df


def main():
    data_dir = os.environ.get("DATA_DIR", "data/retail_db")
    schemas_file = "schemas.json"
    sql_file = "sql/create_tables.sql"

    try:
        engine = get_engine()
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
    except Exception as e:
        print(f"Could not connect to PostgreSQL: {e}")
        sys.exit(1)

    try:
        print("Dropping and recreating tables...")
        create_tables(engine, sql_file)
    except Exception as e:
        print(f"Table creation failed: {e}")
        sys.exit(1)

    for table_name in LOAD_ORDER:
        try:
            df = read_table_files(data_dir, schemas_file, table_name)
            # if_exists="append" keeps the tables we created (with keys)
            df.to_sql(table_name, engine, if_exists="append", index=False, chunksize=10000)
            print(f"Loaded {len(df)} rows into {table_name}")
        except FileNotFoundError as e:
            print(f"File problem: {e}")
            sys.exit(1)
        except Exception as e:
            print(f"Loading {table_name} failed: {e}")
            sys.exit(1)

    print("Done. Run src/validate.py to check the counts.")


if __name__ == "__main__":
    main()
