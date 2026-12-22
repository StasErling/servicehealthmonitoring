from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Index
from sqlalchemy.sql import func
from app.database import Base


class CheckResult(Base):
    __tablename__ = "check_results"

    id = Column(Integer, primary_key=True, index=True)
    machine_id = Column(Integer, ForeignKey("machines.id", ondelete="CASCADE"), nullable=False)
    check_id = Column(String(255), nullable=False)
    type = Column(String(255), nullable=False)
    status = Column(String(10), nullable=False)  # OK / FAIL / ERROR
    comment = Column(String, nullable=True)
    executed_at = Column(DateTime(timezone=True), nullable=False)
    received_at = Column(DateTime(timezone=True), server_default=func.now())

    __table_args__ = (
        Index('idx_check_results_dedup', 'machine_id', 'check_id', 'executed_at', unique=True),
    )