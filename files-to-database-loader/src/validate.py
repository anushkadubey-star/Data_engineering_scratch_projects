import sys

from sqlalchemy import text

from database_loader import LOAD_ORDER, get_engine, read_table_files

# Counts given in the project handout (for the full retail_db data)
EXPECTED = {
    "orders": 68883,
    "order_items": 172198,
    "categories": 58,
    "customers": 12435,
    "departments": 6,
    "products": 1345,
}


def main():
    try:
        engine = get_engine()
        connection = engine.connect()
    except Exception as e:
        print(f"Could not connect to PostgreSQL: {e}")
        sys.exit(1)

    print(f"{'table':<14}{'csv rows':>10}{'db rows':>10}{'expected':>10}  result")
    for table_name in LOAD_ORDER:
        csv_rows = len(read_table_files("data/retail_db", "schemas.json", table_name))
        db_rows = connection.execute(text(f"SELECT COUNT(*) FROM {table_name}")).scalar()
        if csv_rows != db_rows:
            result = "CSV/DB MISMATCH"
        elif db_rows != EXPECTED[table_name]:
            result = "differs from handout"
        else:
            result = "OK"
        print(f"{table_name:<14}{csv_rows:>10}{db_rows:>10}{EXPECTED[table_name]:>10}  {result}")
    connection.close()


if __name__ == "__main__":
    main()
