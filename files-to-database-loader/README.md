# Files to Database Loader

Loads retail CSV files (exported from MySQL) into PostgreSQL using Python and Pandas.

## Objective
Read 6 CSV datasets -> DataFrames -> create PostgreSQL tables -> load -> validate counts.

## Technologies
Python, Pandas (`read_csv`, `to_sql`), SQLAlchemy, psycopg (PostgreSQL driver), python-dotenv, PostgreSQL.

## Tables
departments, categories, products, customers, orders, order_items.

Relationships: categories -> departments, products -> categories, orders -> customers,
order_items -> orders and products.

## Folder structure
```
files-to-database-loader/
├── data/retail_db/<table>/part-00000   # CSV files (no header row)
├── sql/create_tables.sql               # drop + create tables
├── sql/validation_queries.sql          # checks to run in psql
├── src/database_loader.py              # the loader
├── src/validate.py                     # compares CSV rows with DB rows
├── schemas.json                        # column names/types
├── requirements.txt  .env.example  .gitignore
```

**Note:** `data/` currently holds small sample files (3-5 rows per table). To get the handout counts,
replace them with the real retail_db files, keeping the same folder layout.

## Prerequisites
PostgreSQL installed and running, Python 3.

```bash
brew install postgresql@16
brew services start postgresql@16
createdb retail_db
```

## Setup
```bash
cd files-to-database-loader
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env     # then edit .env with your username/password
```
If you installed with Homebrew, your DB user is usually your Mac username and the password can be anything (local trust auth).

## Run
```bash
python src/database_loader.py
python src/validate.py
```
Then run the queries in `sql/validation_queries.sql`:
```bash
psql retail_db -f sql/validation_queries.sql
```

## How it works
1. Reads DB settings from `.env` (stops if any are missing).
2. Connects to PostgreSQL.
3. Runs `sql/create_tables.sql`: **drops and recreates** all tables, so repeated runs never duplicate rows. This means existing data in these six tables is deleted on every run.
4. For each table, in the order departments, categories, products, customers, orders, order_items: reads the CSV (column names from `schemas.json`) and appends it with `to_sql`.

The order matters because a foreign key needs its parent row to exist first.

## Expected counts (from the handout, full data)
orders 68883, order_items 172198, categories 58, customers 12435, departments 6, products 1345.
