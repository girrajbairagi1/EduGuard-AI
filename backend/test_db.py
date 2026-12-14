
from sqlalchemy import text
from database import engine

try:
    with engine.connect() as connection:
        result = connection.execute(
            text("SELECT DATABASE()")
        )
        print("Connected Database:", result.scalar())
        print("MySQL Connection Successful!")

except Exception as e:
    print("Database Connection Failed!")
    print("Error:", e)
