import uuid
import datetime

from sqlalchemy import (
    String,
    DateTime,
    ForeignKey,
    Float,
    Text,
    func
)

from sqlalchemy.orm import (
    DeclarativeBase,
    Mapped,
    mapped_column,
    relationship
)

from sqlalchemy.dialects.postgresql import UUID


class Base(DeclarativeBase):
    pass


class WorkItem(Base):
    __tablename__ = 'work_items'

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )

    component_id: Mapped[str] = mapped_column(
        String(100),
        index=True
    )

    component_type: Mapped[str] = mapped_column(String(50))

    status: Mapped[str] = mapped_column(
        String(20),
        default='OPEN'
    )

    severity: Mapped[str] = mapped_column(String(5))

    signal_count: Mapped[int] = mapped_column(default=1)

    created_at: Mapped[datetime.datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    updated_at: Mapped[datetime.datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now()
    )

    rca = relationship(
        'RCA',
        back_populates='work_item',
        uselist=False
    )


class RCA(Base):
    __tablename__ = 'rca'

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )

    work_item_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey('work_items.id'),
        unique=True
    )

    start_time: Mapped[datetime.datetime] = mapped_column(
        DateTime(timezone=True)
    )

    end_time: Mapped[datetime.datetime] = mapped_column(
        DateTime(timezone=True)
    )

    root_cause_category: Mapped[str] = mapped_column(
        String(100)
    )

    root_cause: Mapped[str] = mapped_column(Text)

    fix_applied: Mapped[str] = mapped_column(Text)

    prevention_steps: Mapped[str] = mapped_column(Text)

    mttr_minutes: Mapped[float] = mapped_column(Float)

    created_at: Mapped[datetime.datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    work_item = relationship(
        'WorkItem',
        back_populates='rca'
    )
