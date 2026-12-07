
import sqlite3

from pathlib import Path

from app.db.database import Base, engine
from app.models.document import Document
from app.models.user import User


DATABASE_PATH = Path("multimodal_ai.db")


def migrate_database():
    # Ensure all new tables, including users, exist
    Base.metadata.create_all(bind=engine)

    connection = sqlite3.connect(DATABASE_PATH)

    try:
        cursor = connection.cursor()

        cursor.execute("PRAGMA table_info(documents)")
        columns = [
            column[1]
            for column in cursor.fetchall()
        ]

        if "user_id" not in columns:
            cursor.execute("""
                ALTER TABLE documents
                ADD COLUMN user_id INTEGER
                REFERENCES users(id)
            """)

            print("Added user_id column successfully!")

        else:
            print("user_id column already exists.")

        cursor.execute("""
            CREATE INDEX IF NOT EXISTS
            ix_documents_user_id
            ON documents(user_id)
        """)

        connection.commit()

        print("Database migration completed!")

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


if __name__ == "__main__":
    migrate_database()
