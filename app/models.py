from sqlalchemy.dialects.mssql import TINYINT
from sqlalchemy import (
    Column,
    Integer,
    String,
    Unicode,
    UnicodeText,
    DateTime,
    Boolean,
    Numeric,
    ForeignKey,
    CheckConstraint,
    Time,
    SmallInteger,
    text
)

from .database import Base


class User(Base):
    __tablename__ = "Users"

    user_id = Column(Integer, primary_key=True, autoincrement=True)

    full_name = Column(Unicode(100), nullable=False)

    phone = Column(String(15), nullable=False, unique=True)

    email = Column(String(100), unique=True, nullable=True)

    password_hash = Column(String(255), nullable=False)

    role = Column(String(20), nullable=False)

    created_at = Column(
        DateTime,
        server_default=text("GETDATE()")
    )

    __table_args__ = (
        CheckConstraint(
            "role IN ('customer', 'admin', 'barber')",
            name="CK_Users_Role"
        ),
    )




class Barber(Base):
    __tablename__ = "Barbers"

    barber_id = Column(
        Integer,
        primary_key=True,
        autoincrement=True
    )

    user_id = Column(
        Integer,
        ForeignKey("Users.user_id"),
        nullable=False,
        unique=True
    )

    bio = Column(UnicodeText, nullable=True)

    photo_url = Column(String(255), nullable=True)

    commission_percent = Column(
        Numeric(5, 2),
        server_default=text("0")
    )

    is_active = Column(
        Boolean,
        server_default=text("1")
    )

    __table_args__ = (
        CheckConstraint(
            "commission_percent BETWEEN 0 AND 100",
            name="CK_Commission"
        ),
    )


class Service(Base):
    __tablename__ = "Services"

    service_id = Column(
        Integer,
        primary_key=True,
        autoincrement=True
    )

    service_name = Column(
        Unicode(100),
        nullable=False
    )

    description = Column(
        UnicodeText,
        nullable=True
    )

    price = Column(
        Numeric(10, 2),
        nullable=False
    )

    duration_minutes = Column(
        Integer,
        nullable=False
    )

    is_active = Column(
        Boolean,
        server_default=text("1")
    )

    __table_args__ = (
        CheckConstraint(
            "price >= 0",
            name="CK_Service_Price"
        ),
        CheckConstraint(
            "duration_minutes > 0",
            name="CK_Service_Duration"
        ),
    )


class BarberService(Base):
    __tablename__ = "Barber_Services"

    barber_id = Column(
        Integer,
        ForeignKey("Barbers.barber_id"),
        primary_key=True
    )

    service_id = Column(
        Integer,
        ForeignKey("Services.service_id"),
        primary_key=True
    )


class WorkSchedule(Base):
    __tablename__ = "Work_Schedules"

    schedule_id = Column(
        Integer,
        primary_key=True,
        autoincrement=True
    )

    barber_id = Column(
        Integer,
        ForeignKey("Barbers.barber_id"),
        nullable=False
    )

    day_of_week = Column(TINYINT, nullable=False)
    start_time = Column(
        Time,
        nullable=False
    )

    end_time = Column(
        Time,
        nullable=False
    )

    is_available = Column(
        Boolean,
        server_default=text("1")
    )

    __table_args__ = (
        CheckConstraint(
            "day_of_week BETWEEN 1 AND 7",
            name="CK_WorkSchedules_Day"
        ),
        CheckConstraint(
            "end_time > start_time",
            name="CK_WorkSchedules_Time"
        ),
    )


class BarberAbsence(Base):
    __tablename__ = "Barber_Absences"

    absence_id = Column(
        Integer,
        primary_key=True,
        autoincrement=True
    )

    barber_id = Column(
        Integer,
        ForeignKey("Barbers.barber_id"),
        nullable=False
    )

    start_datetime = Column(
        DateTime,
        nullable=False
    )

    end_datetime = Column(
        DateTime,
        nullable=False
    )

    reason = Column(
        Unicode(255),
        nullable=True
    )

    __table_args__ = (
        CheckConstraint(
            "end_datetime > start_datetime",
            name="CK_BarberAbsences_Datetime"
        ),
    )


class Appointment(Base):
    __tablename__ = "Appointments"

    appointment_id = Column(
        Integer,
        primary_key=True,
        autoincrement=True
    )

    customer_id = Column(
        Integer,
        ForeignKey("Users.user_id"),
        nullable=False
    )

    barber_id = Column(
        Integer,
        ForeignKey("Barbers.barber_id"),
        nullable=False
    )

    appointment_datetime = Column(
        DateTime,
        nullable=False
    )

    status = Column(
        String(20),
        nullable=False,
        server_default=text("'pending'")
    )

    notes = Column(
        UnicodeText,
        nullable=True
    )

    created_at = Column(
        DateTime,
        server_default=text("GETDATE()")
    )

    __table_args__ = (
        CheckConstraint(
            "status IN ('pending', 'confirmed', 'completed', 'cancelled')",
            name="CK_Appointments_Status"
        ),
    )



class AppointmentService(Base):
    __tablename__ = "Appointment_Services"

    appointment_id = Column(
        Integer,
        ForeignKey("Appointments.appointment_id"),
        primary_key=True
    )

    service_id = Column(
        Integer,
        ForeignKey("Services.service_id"),
        primary_key=True
    )

    price_at_booking = Column(
        Numeric(10, 2),
        nullable=False
    )

    __table_args__ = (
        CheckConstraint(
            "price_at_booking >= 0",
            name="CK_AppointmentServices_Price"
        ),
    )



class Payment(Base):
    __tablename__ = "Payments"

    payment_id = Column(
        Integer,
        primary_key=True,
        autoincrement=True
    )

    appointment_id = Column(
        Integer,
        ForeignKey("Appointments.appointment_id"),
        nullable=False
    )

    amount = Column(
        Numeric(10, 2),
        nullable=False
    )

    payment_method = Column(
        String(30),
        nullable=False
    )

    payment_status = Column(
        String(20),
        nullable=False,
        server_default=text("'pending'")
    )

    transaction_code = Column(
        String(100),
        nullable=True
    )

    paid_at = Column(
        DateTime,
        nullable=True
    )

    __table_args__ = (
        CheckConstraint(
            "amount >= 0",
            name="CK_Payments_Amount"
        ),
        CheckConstraint(
            "payment_method IN ('cash', 'card', 'online')",
            name="CK_Payments_Method"
        ),
        CheckConstraint(
            "payment_status IN ('pending', 'paid', 'failed', 'refunded')",
            name="CK_Payments_Status"
        ),
    )



class Notification(Base):
    __tablename__ = "Notifications"

    notification_id = Column(
        Integer,
        primary_key=True,
        autoincrement=True
    )

    user_id = Column(
        Integer,
        ForeignKey("Users.user_id"),
        nullable=False
    )

    appointment_id = Column(
        Integer,
        ForeignKey("Appointments.appointment_id"),
        nullable=True
    )

    message = Column(
        Unicode(500),
        nullable=False
    )

    notification_type = Column(
        String(30),
        nullable=False
    )

    sent_at = Column(
        DateTime,
        nullable=True
    )

    is_sent = Column(
        Boolean,
        server_default=text("0")
    )


class Expense(Base):
    __tablename__ = "Expenses"

    expense_id = Column(
        Integer,
        primary_key=True,
        autoincrement=True
    )

    amount = Column(
        Numeric(10, 2),
        nullable=False
    )

    category = Column(
        Unicode(50),
        nullable=False
    )

    description = Column(
        UnicodeText,
        nullable=True
    )

    expense_date = Column(
        DateTime,
        nullable=False
    )

    created_at = Column(
        DateTime,
        server_default=text("GETDATE()")
    )

    __table_args__ = (
        CheckConstraint(
            "amount >= 0",
            name="CK_Expenses_Amount"
        ),
    )



