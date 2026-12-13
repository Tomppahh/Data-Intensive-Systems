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

import psycopg
import pymongo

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
    with open(
        "DISDATA/Sales_transactions_2022_2025.csv",
        mode="r",
        newline="",
        encoding="utf-8",
    ) as csvfile:
        data = list(csv.DictReader(csvfile))
        print(len(data))
        print(data[0])
    with open("output.json", mode="w", encoding="utf-8") as jsonfile:
        json.dump(data, jsonfile, indent=4)
    return


def main_menu():
    print("")
    print("1) print from pg")
    print("2) print from mongo")
    print("3) print both")
    print("0) Quit")
    return


def print_mongodb():

    result = mongo_collection.find(
        {"Transaction_ID": "T02011617"}, {"Transaction_ID": 0}
    )
    for row in result:
        print(row)
    return


def print_pg():
    query = "select * from transactions where transaction_id = 'T02011617';"
    pg_cursor.execute(query)
    result = pg_cursor.fetchall()
    for row in result:
        print(row)
    return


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
        elif menu_select == "0":
            return
        else:
            print("Not a valid option.")

    return


main()
