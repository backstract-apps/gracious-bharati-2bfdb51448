

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

engine = create_engine(
     "sqlite+libsql:///embedded.db",
     connect_args={
         "sync_url": "libsql://coll-9159c8ca45ad4a75857f1eedcbabc0c5-mayson.aws-ap-south-1.turso.io",
         "auth_token": "eyJhbGciOiJFZERTQSIsInR5cCI6IkpXVCJ9.eyJpYXQiOjE3ODA0NjQ3NDcsInAiOnsicm9hIjp7Im5zIjpbIjAxOWU4YmY3LWZiMDEtNzM5NC1iNTYxLTU2MDNjNjVlYjRiMiJdfSwicnciOnsibnMiOlsiMDE5ZThiZjctZmIwMS03Mzk0LWI1NjEtNTYwM2M2NWViNGIyIl19fSwicmlkIjoiZDk4NmFmYzYtNzVkMi00ZTk1LTk1YzMtNjlhNzFkNTdlZGNmIn0.oC6SgELBe8wP9I29wDhB4zcPmEC10aFNB3dEmj9_3uwmGaI1NhRlrk3CWHvEFpBTImGxixAV5GM1uGnfUx0rBQ",
     },
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, expire_on_commit=False)
Base = declarative_base()

