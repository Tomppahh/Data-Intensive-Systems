"""Create a program that uses a NoSQL and an SQL database.
Add the attached CSV file as data to your databases so that
1/3 exists in the NoSQL database,
1/3 exists in the SQL database and
1/3 exists in both.
Implement a front where
a user can search for all data that exists in the databases and individually each database.
Allow the user to modify the data and implement a replication protocol in your system."""

import csv
import json
import os

import psycopg
import pymongo

# path to the csv file, based on where this script lives
CSV_PATH = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "DISDATA",
    "Sales_transactions_2022_2025.csv",
)

# Database connections
postgres_db = psycopg.connect(
    host="localhost",
    port="5432",
    dbname="assignment_4",
    user="postgres",
    password="admin",
)
pg_cursor = postgres_db.cursor()
print("postgres ok")

# mongodb
mongo_connection = pymongo.MongoClient("mongodb://localhost:27017")
mongo_db = mongo_connection["assignment_4"]
mongo_collection = mongo_db["transactions"]
print("mongo ok:", mongo_connection.list_database_names())


def initialize_dbs():
    with open(CSV_PATH, mode="r", newline="", encoding="utf-8") as csvfile:
        data = list(csv.DictReader(csvfile))
        print(len(data))
        print(data[0])
    with open("output.json", mode="w", encoding="utf-8") as jsonfile:
        json.dump(data, jsonfile, indent=4)


def load_sql():
    # open the csv and read it row by row
    csvfile = open(CSV_PATH, mode="r", newline="", encoding="utf-8")
    reader = csv.DictReader(csvfile)
    column_names = reader.fieldnames
    if column_names is None:
        print("The csv file seems to be empty")
        csvfile.close()
        return
    all_rows = list(reader)
    csvfile.close()

    # split the rows into three equal piles
    one_third = len(all_rows) // 3
    sql_only_rows = all_rows[:one_third]
    both_rows = all_rows[2 * one_third :]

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

    pg_cursor.execute("SELECT COUNT(*) FROM transactions")
    count = pg_cursor.fetchone()[0]
    postgres_db.commit()
    print("rows in postgres:", count)


def load_mongo():
    # open the csv and read all rows
    csvfile = open(CSV_PATH, mode="r", newline="", encoding="utf-8")
    reader = csv.DictReader(csvfile)
    all_rows = list(reader)
    csvfile.close()

    # split the rows into three equal piles
    one_third = len(all_rows) // 3
    mongo_only_rows = all_rows[one_third : 2 * one_third]  # middle third -> mongo only
    both_rows = all_rows[2 * one_third :]  # last third -> both databases

    # clear old data so we don't double it, then insert
    mongo_collection.delete_many({})
    mongo_collection.insert_many(mongo_only_rows + both_rows)

    print("rows in mongo:", mongo_collection.count_documents({}))

    def load_mongo():
        csvfile = open(CSV_PATH, mode="r", newline="", encoding="utf-8")
        reader = csv.DictReader(csvfile)
        all_rows = list(reader)
        csvfile.close()

        one_third = len(all_rows) // 3
        mongo_only_rows = all_rows[
            one_third : 2 * one_third
        ]  # middle third -> mongo only
        both_rows = all_rows[2 * one_third :]  # last third -> both

        mongo_collection.delete_many({})  # clear old data first
        mongo_collection.insert_many(mongo_only_rows + both_rows)

        print("rows in mongo:", mongo_collection.count_documents({}))


def main_menu():
    print()
    print("1) print from pg")
    print("2) print from mongo")
    print("3) print both")
    print("4) load data from csv to postgres")
    print("5) load data from csv to mongo")
    print("0) Quit")


def print_mongodb():
    transaction_id = input("Transaction_ID to search for: ")
    search_mongo(transaction_id)


def search_mongo(transaction_id):
    result = mongo_collection.find({"Transaction_ID": transaction_id})
    found_anything = False
    for row in result:
        print(row)
        found_anything = True
    if not found_anything:
        print("not found in mongo")


def print_pg():
    transaction_id = input("Transaction_ID to search for: ")
    search_pg(transaction_id)


def search_pg(transaction_id):
    query = 'select * from transactions where "Transaction_ID" = %s;'
    pg_cursor.execute(query, (transaction_id,))
    result = pg_cursor.fetchall()
    if len(result) == 0:
        print("not found in postgres")
    for row in result:
        print(row)


def print_both():
    transaction_id = input("Transaction_ID to search for: ")
    print("--- from postgres ---")
    search_pg(transaction_id)
    print("--- from mongo ---")
    search_mongo(transaction_id)


def update_pg():
    return


def update_mongo():
    return


def main():
    # initialize_dbs()
    menu_select = 99
    while menu_select != "0":
        main_menu()
        print("What would you like to do? ")
        menu_select = input()
        if menu_select == "1":
            print_pg()
        elif menu_select == "2":
            print_mongodb()
        elif menu_select == "3":
            print_both()
        elif menu_select == "4":
            load_sql()
        elif menu_select == "5":
            load_mongo()
        elif menu_select == "0":
            return
        else:
            print("Not a valid option.")

    return


main()
