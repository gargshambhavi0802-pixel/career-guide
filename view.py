from database import connect

db = connect()
for row in db.execute("SELECT * FROM results"):
    print(row)
db.close()