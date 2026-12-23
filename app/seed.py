
from decimal import Decimal
from datetime import time, datetime

from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.models import (
    User,
    Barber,
    Service,
    BarberService,
    WorkSchedule,
    BarberAbsence,
    Appointment,
    AppointmentService,
    Payment,
    Notification
)


def seed_data():
    db: Session = SessionLocal()

    try:
        barber_user = db.query(User).filter(
            User.phone == "09120000003"
        ).first()

        if not barber_user:
            raise Exception("Test barber user not found.")

        barber = db.query(Barber).filter(
            Barber.user_id == barber_user.user_id
        ).first()

        if not barber:
            barber = Barber(
                user_id=barber_user.user_id,
                bio="آرایشگر آزمایشی سالن",
                commission_percent=Decimal("20.00"),
                is_active=True
            )
            db.add(barber)
            db.flush()

        test_services = [
            {
                "service_name": "اصلاح مو",
                "description": "اصلاح و کوتاهی مو",
                "price": Decimal("250000"),
                "duration_minutes": 45
            },
            {
                "service_name": "رنگ مو",
                "description": "رنگ مو با مواد استاندارد",
                "price": Decimal("800000"),
                "duration_minutes": 120
            },
            {
                "service_name": "براشینگ",
                "description": "حالت دادن و براشینگ مو",
                "price": Decimal("300000"),
                "duration_minutes": 40
            }
        ]

        for item in test_services:
            service = db.query(Service).filter(
                Service.service_name == item["service_name"]
            ).first()

            if not service:
                service = Service(**item)
                db.add(service)
                db.flush()

            relation = db.query(BarberService).filter(
                BarberService.barber_id == barber.barber_id,
                BarberService.service_id == service.service_id
            ).first()

            if not relation:
                db.add(
                    BarberService(
                        barber_id=barber.barber_id,
                        service_id=service.service_id
                    )
                )

        db.commit()
        print("Barber profile and services inserted successfully.")

    except Exception as error:
        db.rollback()
        print("Error in seed_data:", error)

    finally:
        db.close()


def seed_work_schedule():
    db: Session = SessionLocal()

    try:
        barber_user = db.query(User).filter(
            User.phone == "09120000003"
        ).first()

        barber = db.query(Barber).filter(
            Barber.user_id == barber_user.user_id
        ).first()

        for day in [1, 2, 3, 4, 5]:
            existing = db.query(WorkSchedule).filter(
                WorkSchedule.barber_id == barber.barber_id,
                WorkSchedule.day_of_week == day
            ).first()

            if not existing:
                db.add(
                    WorkSchedule(
                        barber_id=barber.barber_id,
                        day_of_week=day,
                        start_time=time(9, 0),
                        end_time=time(17, 0),
                        is_available=True
                    )
                )

        db.commit()
        print("Work schedules inserted successfully.")

    except Exception as error:
        db.rollback()
        print("Error in seed_work_schedule:", error)

    finally:
        db.close()


def seed_absence():
    db: Session = SessionLocal()

    try:
        barber_user = db.query(User).filter(
            User.phone == "09120000003"
        ).first()

        barber = db.query(Barber).filter(
            Barber.user_id == barber_user.user_id
        ).first()

        start = datetime(2027, 1, 10, 9, 0)
        end = datetime(2027, 1, 10, 17, 0)

        existing = db.query(BarberAbsence).filter(
            BarberAbsence.barber_id == barber.barber_id,
            BarberAbsence.start_datetime == start,
            BarberAbsence.end_datetime == end
        ).first()

        if not existing:
            db.add(
                BarberAbsence(
                    barber_id=barber.barber_id,
                    start_datetime=start,
                    end_datetime=end,
                    reason="مرخصی آزمایشی"
                )
            )

        db.commit()
        print("Barber absence inserted successfully.")

    except Exception as error:
        db.rollback()
        print("Error in seed_absence:", error)

    finally:
        db.close()


def seed_appointments():
    db: Session = SessionLocal()

    try:
        customer = db.query(User).filter(
            User.phone == "09120000002"
        ).first()

        barber_user = db.query(User).filter(
            User.phone == "09120000003"
        ).first()

        if not customer or not barber_user:
            raise Exception("Customer or barber user not found.")

        barber = db.query(Barber).filter(
            Barber.user_id == barber_user.user_id
        ).first()

        test_appointments = [
            {
                "customer_id": customer.user_id,
                "barber_id": barber.barber_id,
                "appointment_datetime": datetime(2027, 1, 5, 10, 0),
                "status": "confirmed",
                "notes": "نوبت آزمایشی اول"
            },
            {
                "customer_id": customer.user_id,
                "barber_id": barber.barber_id,
                "appointment_datetime": datetime(2027, 1, 6, 11, 0),
                "status": "pending",
                "notes": "نوبت آزمایشی دوم"
            }
        ]

        for item in test_appointments:
            existing = db.query(Appointment).filter(
                Appointment.customer_id == item["customer_id"],
                Appointment.barber_id == item["barber_id"],
                Appointment.appointment_datetime == item["appointment_datetime"]
            ).first()

            if not existing:
                db.add(Appointment(**item))

        db.commit()
        print("Test appointments inserted successfully.")

    except Exception as error:
        db.rollback()
        print("Error in seed_appointments:", error)

    finally:
        db.close()


def seed_appointment_services():
    db: Session = SessionLocal()

    try:
        customer = db.query(User).filter(
            User.phone == "09120000002"
        ).first()

        barber_user = db.query(User).filter(
            User.phone == "09120000003"
        ).first()

        barber = db.query(Barber).filter(
            Barber.user_id == barber_user.user_id
        ).first()

        appointment_1 = db.query(Appointment).filter(
            Appointment.customer_id == customer.user_id,
            Appointment.barber_id == barber.barber_id,
            Appointment.appointment_datetime == datetime(2027, 1, 5, 10, 0)
        ).first()

        appointment_2 = db.query(Appointment).filter(
            Appointment.customer_id == customer.user_id,
            Appointment.barber_id == barber.barber_id,
            Appointment.appointment_datetime == datetime(2027, 1, 6, 11, 0)
        ).first()

        if not appointment_1 or not appointment_2:
            raise Exception("Test appointments not found.")

        service_1 = db.query(Service).filter(
            Service.service_name == "اصلاح مو"
        ).first()

        service_2 = db.query(Service).filter(
            Service.service_name == "رنگ مو"
        ).first()

        service_3 = db.query(Service).filter(
            Service.service_name == "براشینگ"
        ).first()

        if not service_1 or not service_2 or not service_3:
            raise Exception("Test services not found.")

        relations = [
            (appointment_1.appointment_id, service_1.service_id, service_1.price),
            (appointment_2.appointment_id, service_2.service_id, service_2.price),
            (appointment_2.appointment_id, service_3.service_id, service_3.price)
        ]

        for appointment_id, service_id, price in relations:
            existing = db.query(AppointmentService).filter(
                AppointmentService.appointment_id == appointment_id,
                AppointmentService.service_id == service_id
            ).first()

            if not existing:
                db.add(
                    AppointmentService(
                        appointment_id=appointment_id,
                        service_id=service_id,
                        price_at_booking=price
                    )
                )

        db.commit()
        print("Appointment services inserted successfully.")

    except Exception as error:
        db.rollback()
        print("Error in seed_appointment_services:", error)

    finally:
        db.close()


def seed_payments():
    db: Session = SessionLocal()

    try:
        customer = db.query(User).filter(
            User.phone == "09120000002"
        ).first()

        barber_user = db.query(User).filter(
            User.phone == "09120000003"
        ).first()

        if not customer or not barber_user:
            raise Exception("Test users not found.")

        barber = db.query(Barber).filter(
            Barber.user_id == barber_user.user_id
        ).first()

        if not barber:
            raise Exception("Test barber not found.")

        appointment_1 = db.query(Appointment).filter(
            Appointment.customer_id == customer.user_id,
            Appointment.barber_id == barber.barber_id,
            Appointment.appointment_datetime == datetime(2027, 1, 5, 10, 0)
        ).first()

        appointment_2 = db.query(Appointment).filter(
            Appointment.customer_id == customer.user_id,
            Appointment.barber_id == barber.barber_id,
            Appointment.appointment_datetime == datetime(2027, 1, 6, 11, 0)
        ).first()

        if not appointment_1 or not appointment_2:
            raise Exception("Test appointments not found.")

        test_payments = [
            {
                "appointment_id": appointment_1.appointment_id,
                "amount": Decimal("250000"),
                "payment_method": "card",
                "payment_status": "paid",
                "transaction_code": "TEST-TRANSACTION-001",
                "paid_at": datetime(2027, 1, 5, 10, 30)
            },
            {
                "appointment_id": appointment_2.appointment_id,
                "amount": Decimal("1100000"),
                "payment_method": "online",
                "payment_status": "pending",
                "transaction_code": "TEST-TRANSACTION-002",
                "paid_at": None
            }
        ]

        for item in test_payments:
            existing = db.query(Payment).filter(
                Payment.appointment_id == item["appointment_id"]
            ).first()

            if not existing:
                db.add(Payment(**item))

        db.commit()
        print("Test payments inserted successfully.")

    except Exception as error:
        db.rollback()
        print("Error in seed_payments:", error)

    finally:
        db.close()


def seed_notifications():
    db: Session = SessionLocal()

    try:
        customer = db.query(User).filter(
            User.phone == "09120000002"
        ).first()

        barber_user = db.query(User).filter(
            User.phone == "09120000003"
        ).first()

        if not customer or not barber_user:
            raise Exception("Test users not found.")

        barber = db.query(Barber).filter(
            Barber.user_id == barber_user.user_id
        ).first()

        if not barber:
            raise Exception("Test barber not found.")

        appointment_1 = db.query(Appointment).filter(
            Appointment.customer_id == customer.user_id,
            Appointment.barber_id == barber.barber_id,
            Appointment.appointment_datetime == datetime(2027, 1, 5, 10, 0)
        ).first()

        appointment_2 = db.query(Appointment).filter(
            Appointment.customer_id == customer.user_id,
            Appointment.barber_id == barber.barber_id,
            Appointment.appointment_datetime == datetime(2027, 1, 6, 11, 0)
        ).first()

        if not appointment_1 or not appointment_2:
            raise Exception("Test appointments not found.")

        test_notifications = [
            {
                "user_id": customer.user_id,
                "appointment_id": appointment_1.appointment_id,
                "message": "نوبت شما با موفقیت تأیید شد.",
                "notification_type": "appointment_confirmed",
                "sent_at": datetime(2027, 1, 4, 12, 0),
                "is_sent": True
            },
            {
                "user_id": customer.user_id,
                "appointment_id": appointment_2.appointment_id,
                "message": "یادآوری: نوبت شما فردا ساعت ۱۱ است.",
                "notification_type": "appointment_reminder",
                "sent_at": None,
                "is_sent": False
            },
            {
                "user_id": barber_user.user_id,
                "appointment_id": appointment_2.appointment_id,
                "message": "یک نوبت جدید برای شما ثبت شده است.",
                "notification_type": "new_appointment",
                "sent_at": datetime(2027, 1, 5, 9, 0),
                "is_sent": True
            }
        ]

        for item in test_notifications:
            existing = db.query(Notification).filter(
                Notification.user_id == item["user_id"],
                Notification.appointment_id == item["appointment_id"],
                Notification.notification_type == item["notification_type"]
            ).first()

            if not existing:
                db.add(Notification(**item))

        db.commit()
        print("Test notifications inserted successfully.")

    except Exception as error:
        db.rollback()
        print("Error in seed_notifications:", error)

    finally:
        db.close()


if __name__ == "__main__":
    seed_data()
    seed_work_schedule()
    seed_absence()
    seed_appointments()
    seed_appointment_services()
    seed_payments()
    seed_notifications()
