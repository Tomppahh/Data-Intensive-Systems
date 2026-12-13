"""Create a program that uses a NoSQL and an SQL database.
Add the attached CSV file as data to your databases so that
1/3 exists in the NoSQL database,
1/3 exists in the SQL database and
1/3 exists in both.
Implement a front where
a user can search for all data that exists in the databases and individually each database.
Allow the user to modify the data and implement a replication protocol in your system."""

import os
import sys

sys.path.append(
    os.path.dirname(os.path.abspath(__file__))
)  # lets the program start from any folder

import menu

try:
    menu.main()
except KeyboardInterrupt:
    print()
    print("Goodbye!")
