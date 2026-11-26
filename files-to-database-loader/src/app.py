import os

import pandas as pd
import streamlit as st
from sqlalchemy import text

from database_loader import LOAD_ORDER, create_tables, get_engine, read_table_files
from validate import EXPECTED

data_dir = os.environ.get("DATA_DIR", "data/retail_db")
schemas_file = "schemas.json"
sql_file = "sql/create_tables.sql"

st.title("Files to Database Loader")
st.write("Load retail_db CSV files into PostgreSQL. Connection settings come from your .env file.")

data_dir = st.text_input("CSV folder", data_dir)

# ---------- Connection ----------
st.header("1. Connection")
if st.button("Test connection"):
    try:
        engine = get_engine()
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
        st.success("Connected to PostgreSQL")
    except Exception as e:
        st.error(f"Could not connect: {e}")

# ---------- CSV preview ----------
st.header("2. Preview CSV data")
preview_name = st.selectbox("Table", LOAD_ORDER)
if st.button("Show first 5 rows"):
    try:
        df = read_table_files(data_dir, schemas_file, preview_name)
        st.write(f"{len(df)} rows in CSV files")
        st.dataframe(df.head(5))
    except Exception as e:
        st.error(f"Could not read {preview_name}: {e}")

# ---------- Load ----------
st.header("3. Load into PostgreSQL")
st.warning("Loading DROPS and recreates all six tables, so existing data in them is deleted.")
confirmed = st.checkbox("I understand, drop and recreate the tables")
if st.button("Load data", disabled=not confirmed):
    try:
        engine = get_engine()
        create_tables(engine, sql_file)
        st.success("Tables recreated")
    except Exception as e:
        st.error(f"Table creation failed: {e}")
        engine = None

    if engine is not None:
        for table_name in LOAD_ORDER:
            try:
                df = read_table_files(data_dir, schemas_file, table_name)
                df.to_sql(table_name, engine, if_exists="append", index=False, chunksize=10000)
                st.success(f"Loaded {len(df)} rows into {table_name}")
            except FileNotFoundError as e:
                st.error(f"File problem: {e}")
                break
            except Exception as e:
                st.error(f"Loading {table_name} failed: {e}")
                break

# ---------- Validate ----------
st.header("4. Validate")
if st.button("Validate counts"):
    try:
        engine = get_engine()
        rows = []
        with engine.connect() as connection:
            for table_name in LOAD_ORDER:
                csv_rows = len(read_table_files(data_dir, schemas_file, table_name))
                db_rows = connection.execute(text(f"SELECT COUNT(*) FROM {table_name}")).scalar()
                if csv_rows != db_rows:
                    result = "CSV/DB MISMATCH"
                elif db_rows != EXPECTED[table_name]:
                    result = "differs from handout"
                else:
                    result = "OK"
                rows.append({"table": table_name, "csv_rows": csv_rows, "db_rows": db_rows,
                             "expected": EXPECTED[table_name], "result": result})
        st.table(pd.DataFrame(rows))
    except Exception as e:
        st.error(f"Validation failed: {e}")
