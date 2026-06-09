

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

engine = create_engine(
     "sqlite+libsql:///embedded.db",
     connect_args={
         "sync_url": "libsql://coll-18c16b6a4bc34e50b2f93c400fabf789-mayson.aws-ap-south-1.turso.io",
         "auth_token": "eyJhbGciOiJFZERTQSIsInR5cCI6IkpXVCJ9.eyJpYXQiOjE3ODEwMDg2MTEsInAiOnsicm9hIjp7Im5zIjpbIjAxOWVhYzYyLWIwMDEtN2MzOS1iNTBhLTA2YWY0NWFhNDhiNCJdfSwicnciOnsibnMiOlsiMDE5ZWFjNjItYjAwMS03YzM5LWI1MGEtMDZhZjQ1YWE0OGI0Il19fSwicmlkIjoiZjdlNDAxNTMtYWZiMy00ZjFhLWIyOTQtMGE3NjA1NWY3NjJiIn0.fcElNMg8nAriG6ZLRQRidJzG38Auic58JAIbJjlCVIjlEjTst5EQRzcqModRJ741nio_aAWlGA1Bcfejk8GDDA",
     },
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, expire_on_commit=False)
Base = declarative_base()

