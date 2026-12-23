from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey
from app.database import Base


class CheckResult(Base):
    __tablename__ = "check_results"

    id = Column(Integer, primary_key=True)
    machine_id = Column(Integer, ForeignKey("machines.id", ondelete="CASCADE"), nullable=False)
    type = Column(String(255), nullable=False)
    check_id = Column(Text)
    status = Column(String(10))                   # OK / FAIL / ERROR
    comment = Column(Text)
    timestamp = Column(DateTime(timezone=True), nullable=False)  # = executed_at агента