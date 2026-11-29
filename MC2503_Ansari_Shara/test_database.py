from src.database import Database

db = Database()

username = "Rahul"

files = db.get_user_files(username)

print("\nUser Files")
print("-" * 40)

for file in files:
    print(file)

db.close()