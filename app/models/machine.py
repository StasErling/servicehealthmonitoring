from sqlalchemy import Column, Integer, String, DateTime
from app.database import Base


class Machine(Base):
    __tablename__ = "machines"

    id = Column(Integer, primary_key=True)
    hostname = Column(String(255), nullable=False)
    last_seen = Column(DateTime(timezone=True))