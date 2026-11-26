import glob
import json
import os
import sys

import pandas as pd


def get_columns(schemas_file, dataset_name):
    # Read schemas.json and return the column names of one dataset, in order
    with open(schemas_file) as f:
        schemas = json.load(f)
    if dataset_name not in schemas:
        raise KeyError(f"'{dataset_name}' not found in {schemas_file}")
    column_details = sorted(schemas[dataset_name], key=lambda c: c["column_position"])
    return [c["column_name"] for c in column_details]


def convert_dataset(src_base_dir, tgt_base_dir, schemas_file, dataset_name):
    # Convert every CSV file of one dataset into one JSON-lines file
    csv_files = glob.glob(f"{src_base_dir}/{dataset_name}/part-*")
    if len(csv_files) == 0:
        raise FileNotFoundError(f"No CSV files found in {src_base_dir}/{dataset_name}")

    columns = get_columns(schemas_file, dataset_name)

    # e.g. data/retail_db/orders_json
    tgt_dir = f"{tgt_base_dir}/{dataset_name}_json"
    os.makedirs(tgt_dir, exist_ok=True)

    for csv_file in sorted(csv_files):
        file_name = os.path.basename(csv_file)  # e.g. part-00000
        df = pd.read_csv(csv_file, names=columns)  # CSV has no header row
        df.to_json(f"{tgt_dir}/{file_name}", orient="records", lines=True)
        print(f"{dataset_name}: {len(df)} records written to {tgt_dir}/{file_name}")


def main():
    try:
        src_base_dir = os.environ["SRC_BASE_DIR"]
        tgt_base_dir = os.environ["TGT_BASE_DIR"]
    except KeyError as e:
        print(f"Environment variable {e} is not set. See README.")
        sys.exit(1)
    schemas_file = os.environ.get("SCHEMAS_FILE", "schemas.json")

    if not os.path.isdir(src_base_dir):
        print(f"Source directory not found: {src_base_dir}")
        sys.exit(1)

    # Optional: python src/file_converter.py orders order_items
    if len(sys.argv) > 1:
        datasets = sys.argv[1:]
    else:
        datasets = ["departments", "categories", "products", "customers", "orders", "order_items"]

    failed = []
    for dataset_name in datasets:
        try:
            convert_dataset(src_base_dir, tgt_base_dir, schemas_file, dataset_name)
        except FileNotFoundError as e:
            print(f"Missing file/folder: {e}")
            failed.append(dataset_name)
        except pd.errors.ParserError as e:
            print(f"Invalid CSV for {dataset_name}: {e}")
            failed.append(dataset_name)
        except pd.errors.EmptyDataError:
            print(f"CSV for {dataset_name} is empty")
            failed.append(dataset_name)
        except Exception as e:
            print(f"Could not convert {dataset_name}: {e}")
            failed.append(dataset_name)

    if failed:
        print(f"Failed datasets: {failed}")
        sys.exit(1)
    print("All datasets converted.")


if __name__ == "__main__":
    main()
