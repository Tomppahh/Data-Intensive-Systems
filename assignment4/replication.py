from datetime import datetime

import database

# every time a change is copied from one database to the other,
# we write it down here
replication_log = database.mongo_db["replication_log"]


def update_postgres(transaction_id, field, new_value):
    query = 'update transactions set "' + field + '" = %s where "Transaction_ID" = %s;'
    database.pg_cursor.execute(query, (new_value, transaction_id))
    database.postgres_db.commit()


def update_mongo(transaction_id, field, new_value):
    database.mongo_collection.update_many(
        {"Transaction_ID": transaction_id}, {"$set": {field: new_value}}
    )


def write_to_log(transaction_id, field, new_value, note):
    entry = {
        "time": str(datetime.now()),
        "transaction_id": transaction_id,
        "field": field,
        "new_value": new_value,
        "note": note,
    }
    replication_log.insert_one(entry)


def clear_log():
    # empty the replication log, used when data is reloaded from the csv
    replication_log.delete_many({})


def update_record(transaction_id, field, new_value, in_postgres, in_mongo):
    # update the record in every database where it exists
    if in_postgres:
        update_postgres(transaction_id, field, new_value)
        print("Record updated in postgres.")

    if in_mongo:
        update_mongo(transaction_id, field, new_value)
        if in_postgres:
            # the record lives in both databases, so this write is
            # a replication of the postgres change
            write_to_log(
                transaction_id,
                field,
                new_value,
                "change replicated from postgres to mongo",
            )
            print("Change replicated to mongo.")
        else:
            print("Record updated in mongo.")
