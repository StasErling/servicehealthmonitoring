from sqlalchemy import Column, String, Integer, DateTime
from sqlalchemy.sql import func
from app.database import Base

class Machine(Base):
    __tablename__ = "machines"

    id = Column(Integer, primary_key=True, index=True)
    hostname = Column(String(255), nullable=False, unique=True)
    auth_token = Column(String(255), nullable=False)
    last_seen = Column(DateTime(timezone=True), server_default=func.now())
