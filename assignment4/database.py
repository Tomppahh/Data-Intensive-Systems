import csv
import os
import re

import psycopg
import pymongo

# path to the csv file, based on where this script lives
CSV_PATH = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "DISDATA",
    "Sales_transactions_2022_2025.csv",
)

# Database connections
try:
    postgres_db = psycopg.connect(
        host="localhost",
        port="5432",
        dbname="assignment_4",
        user="postgres",
        password="admin",
    )
    pg_cursor = postgres_db.cursor()
    print("postgres ok")
except psycopg.OperationalError:
    print("Could not connect to postgres. Is the database running?")
    exit()

try:
    mongo_connection = pymongo.MongoClient(
        "mongodb://localhost:27017", serverSelectionTimeoutMS=5000
    )
    mongo_connection.list_database_names()  # forces a real connection attempt
    mongo_db = mongo_connection["assignment_4"]
    mongo_collection = mongo_db["transactions"]
    print("mongo ok")
except pymongo.errors.ServerSelectionTimeoutError:
    print("Could not connect to mongo. Is the database running?")
    exit()


def read_csv_rows():
    # open the csv and read all rows into a list
    csvfile = open(CSV_PATH, mode="r", newline="", encoding="utf-8")
    reader = csv.DictReader(csvfile)
    column_names = reader.fieldnames
    if column_names is None:
        print("The csv file seems to be empty")
        csvfile.close()
        exit()
    all_rows = list(reader)
    csvfile.close()
    return column_names, all_rows


def read_dictionary():
    # read the data dictionary so we can show what each column means
    dictionary_path = os.path.join(
        os.path.dirname(os.path.abspath(__file__)),
        "DISDATA",
        "sales_data_dictionary.csv",
    )
    csvfile = open(dictionary_path, mode="r", newline="", encoding="utf-8")
    reader = csv.DictReader(csvfile)
    descriptions = {}
    for row in reader:
        descriptions[row["Column_Name"]] = row["Description"]
    csvfile.close()
    return descriptions


def load_sql():
    column_names, all_rows = read_csv_rows()

    # split the rows into three equal piles
    one_third = len(all_rows) // 3
    sql_only_rows = all_rows[:one_third]  # first third -> sql only
    both_rows = all_rows[2 * one_third :]  # last third -> both databases

    # build the CREATE TABLE statement, every column is TEXT
    column_defs = ""
    for name in column_names:
        column_defs = column_defs + '"' + name + '" TEXT, '
    column_defs = column_defs[:-2]  # remove the trailing comma

    pg_cursor.execute("DROP TABLE IF EXISTS transactions")
    pg_cursor.execute("CREATE TABLE transactions (" + column_defs + ")")

    # build the INSERT statement
    column_list = ""
    for name in column_names:
        column_list = column_list + '"' + name + '", '
    column_list = column_list[:-2]

    question_marks = ""
    for name in column_names:
        question_marks = question_marks + "%s, "
    question_marks = question_marks[:-2]

    insert_sql = (
        "INSERT INTO transactions (" + column_list + ") VALUES (" + question_marks + ")"
    )

    # turn each row dict into a tuple in the same order as the columns
    rows_to_insert = []
    for row in sql_only_rows + both_rows:
        values = []
        for name in column_names:
            values.append(row[name])
        rows_to_insert.append(tuple(values))

    pg_cursor.executemany(insert_sql, rows_to_insert)
    postgres_db.commit()

    print("rows in postgres:", len(rows_to_insert))


def load_mongo():
    column_names, all_rows = read_csv_rows()

    # split the rows into three equal piles
    one_third = len(all_rows) // 3
    mongo_only_rows = all_rows[one_third : 2 * one_third]  # middle third -> mongo only
    both_rows = all_rows[2 * one_third :]  # last third -> both databases

    # clear old data so we don't double it, then insert
    mongo_collection.delete_many({})
    mongo_collection.insert_many(mongo_only_rows + both_rows)

    print("rows in mongo:", mongo_collection.count_documents({}))


def search_postgres(search_term):
    # match transaction id exactly, customer and product name partially
    like_term = "%" + search_term + "%"
    query = (
        "select * from transactions "
        'where "Transaction_ID" = %s '
        'or "Customer_Name" ilike %s '
        'or "Product_Name" ilike %s;'
    )
    pg_cursor.execute(query, (search_term, like_term, like_term))
    rows = pg_cursor.fetchall()

    # find out the column names so we can read the results by name
    column_names = []
    for column in pg_cursor.description:
        column_names.append(column.name)

    results = []
    for row in rows:
        record = {}
        for i in range(len(column_names)):
            record[column_names[i]] = row[i]
        results.append(record)
    return results


def search_mongo(search_term):
    # match transaction id exactly, customer and product name partially
    # re.IGNORECASE makes the name search case-insensitive
    name_pattern = re.compile(search_term, re.IGNORECASE)
    query = {
        "$or": [
            {"Transaction_ID": search_term},
            {"Customer_Name": name_pattern},
            {"Product_Name": name_pattern},
        ]
    }
    results = []
    for row in mongo_collection.find(query):
        results.append(row)
    return results
