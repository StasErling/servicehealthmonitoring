from sqlalchemy import Column, Integer, Text, ForeignKey
from sqlalchemy.dialects.postgresql import JSONB
from app.database import Base


class Check(Base):
    __tablename__ = "config"

    id = Column(Integer, primary_key=True)
    machine_id = Column(Integer, ForeignKey("machines.id", ondelete="CASCADE"), nullable=False)
    type = Column(Text, nullable=False)          # systemd / http / file
    config = Column(JSONB, nullable=False)        # {"check_id": ..., "target": ..., ...}