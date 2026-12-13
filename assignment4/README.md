# Assignment 4

A program that uses a PostgreSQL (SQL) and a MongoDB (NoSQL) database together.

## What it does

The program loads the sales data from `DISDATA/Sales_transactions_2022_2025.csv` into both databases:

- first third of the rows goes to postgres only
- middle third goes to mongo only
- last third goes to both

After loading, both databases hold 12030 rows each: 6015 of their own plus 6015 shared.

## How to run

Needs python3 with `pymongo` and `psycopg` installed, and both databases running.

```
cd assignment4
python3 main.py
```

## The menu

- `1) Search both databases` — searches both, a record found in both is shown once, tagged `[both]`
- `2) Search postgres only`
- `3) Search mongo only`
- `4) Modify a record` — asks for the Transaction_ID, shows the record, then asks which field to change and the new value
- `5) Reload data from csv` — empties both databases and the replication log, then loads the csv again
- `0) Quit`

Search matches a Transaction_ID exactly, or customer and product names partially. A single result is shown as a full record with an explanation of every column, taken from `DISDATA/sales_data_dictionary.csv`.

## Replication

The last third of the data exists in both databases. When such a record is modified, the change is first written to postgres and then copied to mongo. Every copied change is written to the `replication_log` collection in mongo, so it is possible to see what has been replicated and when.

## Files

- `main.py` — starts the program
- `database.py` — database connections, loading and searching
- `menu.py` — everything the user sees
- `replication.py` — updating records and copying changes between the databases
