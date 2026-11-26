# File Format Converter

Converts the CSV files exported from a MySQL retail database into newline-delimited JSON files using Python and Pandas.

> **Note:** Built while following a Data Engineering course, with AI assistance for the initial scaffolding.
> I reviewed, ran and tested each part. The CSVs in `data/retail_db/` are small **fake sample files** for testing, not real data.
> The `schemas.json` was written from the course ER diagram.

## Objective
JSON is easier for downstream applications to use than CSV. This project reads the CSVs for 6 tables
(departments, categories, products, customers, orders, order_items) and writes JSON versions of them.

## Technologies
- Python 3
- Pandas
- Streamlit (simple web UI)

## Folder structure
```
file-format-converter/
├── data/retail_db/            <- put your CSV folders here
│   ├── departments/part-00000
│   ├── categories/part-00000
│   ├── products/part-00000
│   ├── customers/part-00000
│   ├── orders/part-00000
│   └── order_items/part-00000
├── src/
│   ├── file_converter.py      <- the converter
│   ├── validate.py            <- checks the output
│   └── app.py                 <- simple web UI (Streamlit)
├── schemas.json               <- column names for each table
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```
Output is created automatically as `data/retail_db/<table>_json/part-00000`.

## Setup (macOS, VS Code terminal)
```bash
cd file-format-converter
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## Set environment variables
```bash
export SRC_BASE_DIR=data/retail_db
export TGT_BASE_DIR=data/retail_db
export SCHEMAS_FILE=schemas.json
```
`SRC_BASE_DIR` and `TGT_BASE_DIR` are required. `SCHEMAS_FILE` defaults to `schemas.json`.

## Run
```bash
python src/file_converter.py                       # all 6 tables
python src/file_converter.py orders order_items    # only some tables
```

## How the conversion works
1. Read the column names for a table from `schemas.json` (the CSV files have no header row).
2. Find the CSV files with `glob` (`data/retail_db/orders/part-*`).
3. Read each one with `pd.read_csv(file, names=columns)`.
4. Create the output folder (`orders_json`) if it is missing.
5. Write with `df.to_json(path, orient="records", lines=True)`: one JSON object per line.

## Validate
```bash
python src/validate.py
```
For each table it checks that the JSON folder exists, the columns match `schemas.json`, and the CSV row count equals the JSON row count.

Manual check in a Python shell or notebook:
```python
import pandas as pd
orders = pd.read_json('data/retail_db/orders_json/part-00000', lines=True)
print(orders.count())
order_items = pd.read_json('data/retail_db/order_items_json/part-00000', lines=True)
print(order_items.count())
```

## Simple UI
```bash
streamlit run src/app.py
```
Opens in your browser. Choose folders and datasets, then click **Convert**, **Validate output**, or **Show first 5 records**.
Run it from the project folder so the default paths (`data/retail_db`, `schemas.json`) work.

## Important note about schemas.json
The `schemas.json` here was written from the ER diagram (column names and order). If you have the
original `schemas.json` from the course, replace this file with it.

## What I want to do next
- Add a loader that writes these files into a database (Project 2 in the course).
- Try other output formats such as Parquet.
