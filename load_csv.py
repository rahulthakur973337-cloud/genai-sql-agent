import sqlite3

#Pandas is an open-source Python library used for data manipulation, cleaning, and analysis.
#Think of it as Excel on steroids inside your code
import pandas as pd

# 1. Read the CSV file into a Pandas DataFrame
csv_file = "students.csv" #You are just saving the address/name of the file as a plain string
df = pd.read_csv(csv_file) #This is the line where Pandas actually opens the file at that address, reads all 1,000 rows of content, and stores the real table inside the variable df

# 2. Quick safety check: strip accidental spaces from column names
df.columns = df.columns.str.strip()

# 3. Connect to college.db (normal write mode, since this is a one-time loader)
conn = sqlite3.connect("college.db")

# 4. Write all rows into the 'students' table in one shot
# Use if_exists="replace" to overwrite, or "append" to add onto existing rows
df.to_sql("students", conn, if_exists="replace", index=False)

conn.close()
print(f"Done! Loaded {len(df)} student records from {csv_file} into college.db.")