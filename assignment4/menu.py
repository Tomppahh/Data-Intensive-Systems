import database
import replication


def show_results(results):
    # results is a list of [record, where] pairs, where is
    # "postgres", "mongo" or "both"
    if len(results) == 0:
        print("Nothing found.")
        return

    # a single result is more useful as a full record
    if len(results) == 1:
        show_full_record(results[0][0], results[0][1])
        return

    # show results in pages of 20, ask before each next page
    page_size = 20
    shown = 0
    while shown < len(results):
        for row, where in results[shown : shown + page_size]:
            print(
                "[" + where + "]",
                "ID:",
                row["Transaction_ID"],
                "| customer:",
                row["Customer_Name"],
                "| product:",
                row["Product_Name"],
                "| total:",
                row["Sales_Amount"],
            )
        shown = shown + page_size
        if shown < len(results):
            answer = input("Show " + str(page_size) + " more? (y/n): ")
            if answer.strip().lower() != "y":
                break
    print(len(results), "result(s)")


def show_full_record(record, database_name):
    # print every field of one record together with what it means
    descriptions = database.read_dictionary()
    print()
    print("--- record from " + database_name + " ---")
    for field in record:
        if field == "_id":
            continue
        description = descriptions.get(field, "no description")
        print(field, "(" + description + "):", record[field])


def merge_duplicates(results):
    # when searching both databases, a record that exists in both
    # only needs to be shown once, tagged as "both"
    mongo_ids = []
    for row, where in results:
        if where == "mongo":
            mongo_ids.append(row["Transaction_ID"])

    merged = []
    shown_ids = []
    for row, where in results:
        transaction_id = row["Transaction_ID"]

        # the postgres copy of a shared record becomes "both"
        if where == "postgres" and transaction_id in mongo_ids:
            merged.append([row, "both"])
            shown_ids.append(transaction_id)
        # the mongo copy of a shared record is skipped
        elif transaction_id in shown_ids:
            continue
        else:
            merged.append([row, where])
    return merged


def do_search(where):
    search_term = input("Search for (transaction id, customer or product name): ")
    if search_term.strip() == "":
        print("You did not type anything.")
        return

    # if results in both, tell in bot, else tell where data is
    results = []
    if where == "both" or where == "postgres":
        for row in database.search_postgres(search_term):
            results.append([row, "postgres"])
    if where == "both" or where == "mongo":
        for row in database.search_mongo(search_term):
            results.append([row, "mongo"])

    if where == "both":
        results = merge_duplicates(results)

    show_results(results)


def modify_record():
    transaction_id = input("Transaction_ID of the record to modify: ").strip()
    if transaction_id == "":
        print("You did not type anything.")
        return

    postgres_rows = database.search_postgres(transaction_id)
    mongo_rows = database.search_mongo(transaction_id)

    in_postgres = len(postgres_rows) > 0
    in_mongo = len(mongo_rows) > 0

    if not in_postgres and not in_mongo:
        print("Record not found in any database.")
        return

    if in_postgres:
        show_full_record(postgres_rows[0], "postgres")
    if in_mongo:
        show_full_record(mongo_rows[0], "mongo")

    field = input("Which field do you want to change? (e.g. Order_Status): ").strip()
    new_value = input("New value for " + field + ": ").strip()

    if in_postgres:
        record = postgres_rows[0]
    else:
        record = mongo_rows[0]
    if field not in record:
        print("There is no field called '" + field + "'.")
        return

    replication.update_record(transaction_id, field, new_value, in_postgres, in_mongo)


def main_menu():
    print()
    print("1) Search both databases")
    print("2) Search postgres only")
    print("3) Search mongo only")
    print("4) Modify a record")
    print("5) Reload data from csv")
    print("0) Quit")


def main():
    while True:
        main_menu()
        choice = input("What would you like to do? ").strip()

        if choice == "1":
            do_search("both")
        elif choice == "2":
            do_search("postgres")
        elif choice == "3":
            do_search("mongo")
        elif choice == "4":
            modify_record()
        elif choice == "5":
            replication.clear_log()
            database.load_sql()
            database.load_mongo()
        elif choice == "0":
            print("Goodbye!")
            break
        else:
            print("Not a valid option, please type a number from the menu.")
