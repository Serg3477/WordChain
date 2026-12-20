from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship

from app.db.base import Base
from sqlalchemy.dialects.postgresql import ARRAY


class Set(Base):
    __tablename__ = "sets"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)

    name = Column(String(100), nullable=False)
    description = Column(ARRAY(String), nullable=True)

    source_lang = Column(String(16), nullable=True)
    target_lang = Column(String(16), nullable=True)

    generated_text = Column(String, nullable=True)
    text_translation = Column(String, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())



    # user = relationship("User", back_populates="sets")
    words = relationship(
        "Word",
        secondary="set_words",
        back_populates="sets",
        lazy="selectin",
    )

    user = relationship(
        "User",
        back_populates="sets"
    )

