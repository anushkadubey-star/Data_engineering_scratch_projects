import glob
import os

import pandas as pd
import streamlit as st

from file_converter import convert_dataset, get_columns

all_datasets = ["departments", "categories", "products", "customers", "orders", "order_items"]

st.title("File Format Converter")
st.write("Convert retail_db CSV files into JSON (one record per line).")

# Folder settings (default to the environment variables if they are set)
src_base_dir = st.text_input("Source folder (CSV)", os.environ.get("SRC_BASE_DIR", "data/retail_db"))
tgt_base_dir = st.text_input("Target folder (JSON)", os.environ.get("TGT_BASE_DIR", "data/retail_db"))
schemas_file = st.text_input("Schemas file", os.environ.get("SCHEMAS_FILE", "schemas.json"))

selected = st.multiselect("Datasets to convert", all_datasets, default=all_datasets)

# ---------- Convert ----------
if st.button("Convert"):
    if not os.path.isdir(src_base_dir):
        st.error(f"Source folder not found: {src_base_dir}")
    else:
        for dataset_name in selected:
            try:
                convert_dataset(src_base_dir, tgt_base_dir, schemas_file, dataset_name)
                st.success(f"{dataset_name} converted")
            except FileNotFoundError as e:
                st.error(f"Missing file/folder: {e}")
            except pd.errors.ParserError as e:
                st.error(f"Invalid CSV for {dataset_name}: {e}")
            except pd.errors.EmptyDataError:
                st.error(f"CSV for {dataset_name} is empty")
            except Exception as e:
                st.error(f"Could not convert {dataset_name}: {e}")

# ---------- Validate ----------
st.header("Validate")
if st.button("Validate output"):
    rows = []
    for dataset_name in selected:
        try:
            columns = get_columns(schemas_file, dataset_name)
            csv_count = 0
            json_count = 0
            columns_ok = True
            for csv_file in sorted(glob.glob(f"{src_base_dir}/{dataset_name}/part-*")):
                json_file = f"{tgt_base_dir}/{dataset_name}_json/{os.path.basename(csv_file)}"
                csv_count += len(pd.read_csv(csv_file, names=columns))
                json_df = pd.read_json(json_file, lines=True)
                json_count += len(json_df)
                if list(json_df.columns) != columns:
                    columns_ok = False
            if csv_count == 0:
                status = "No CSV files found"
            elif csv_count == json_count and columns_ok:
                status = "OK"
            else:
                status = "FAIL"
            rows.append({"dataset": dataset_name, "csv_rows": csv_count, "json_rows": json_count,
                         "columns_match_schema": columns_ok, "status": status})
        except Exception as e:
            rows.append({"dataset": dataset_name, "csv_rows": None, "json_rows": None,
                         "columns_match_schema": None, "status": f"Error: {e}"})
    st.table(pd.DataFrame(rows))

# ---------- Preview ----------
st.header("Preview JSON")
preview_name = st.selectbox("Dataset", all_datasets)
if st.button("Show first 5 records"):
    try:
        json_file = f"{tgt_base_dir}/{preview_name}_json/part-00000"
        st.dataframe(pd.read_json(json_file, lines=True).head(5))
    except Exception as e:
        st.error(f"Could not read {preview_name} JSON: {e}")
