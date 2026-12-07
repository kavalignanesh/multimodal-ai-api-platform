
from app.db.database import Base, engine
from app.models.document import Document

try:
    Base.metadata.create_all(bind=engine)

    print("Database connected successfully!")
    print("Documents table created successfully!")

except Exception as error:
    print("Error:", error)
