import glob
import os
import sys

import pandas as pd

from file_converter import get_columns

datasets = ["departments", "categories", "products", "customers", "orders", "order_items"]


def validate_dataset(src_base_dir, tgt_base_dir, schemas_file, dataset_name):
    # Returns True if the JSON output looks correct
    tgt_dir = f"{tgt_base_dir}/{dataset_name}_json"
    if not os.path.isdir(tgt_dir):
        print(f"FAIL {dataset_name}: folder {tgt_dir} does not exist")
        return False

    expected_columns = get_columns(schemas_file, dataset_name)
    csv_count = 0
    json_count = 0
    ok = True

    for csv_file in sorted(glob.glob(f"{src_base_dir}/{dataset_name}/part-*")):
        json_file = f"{tgt_dir}/{os.path.basename(csv_file)}"
        if not os.path.exists(json_file):
            print(f"FAIL {dataset_name}: {json_file} is missing")
            ok = False
            continue
        csv_df = pd.read_csv(csv_file, names=expected_columns)
        json_df = pd.read_json(json_file, lines=True)
        csv_count += len(csv_df)
        json_count += len(json_df)
        if list(json_df.columns) != expected_columns:
            print(f"FAIL {dataset_name}: columns {list(json_df.columns)} != schema {expected_columns}")
            ok = False

    if csv_count != json_count:
        print(f"FAIL {dataset_name}: CSV rows {csv_count} != JSON rows {json_count}")
        ok = False
    if ok:
        print(f"OK   {dataset_name}: {csv_count} CSV rows = {json_count} JSON rows, columns match schema")
    return ok


def main():
    try:
        src_base_dir = os.environ["SRC_BASE_DIR"]
        tgt_base_dir = os.environ["TGT_BASE_DIR"]
    except KeyError as e:
        print(f"Environment variable {e} is not set. See README.")
        sys.exit(1)
    schemas_file = os.environ.get("SCHEMAS_FILE", "schemas.json")

    all_ok = True
    for dataset_name in datasets:
        try:
            if not validate_dataset(src_base_dir, tgt_base_dir, schemas_file, dataset_name):
                all_ok = False
        except Exception as e:
            print(f"FAIL {dataset_name}: {e}")
            all_ok = False
    sys.exit(0 if all_ok else 1)


if __name__ == "__main__":
    main()
