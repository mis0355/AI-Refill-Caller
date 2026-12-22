
from datetime import date, timedelta

from database.db import (
    get_connection,
    initialize_database
)


CUSTOMERS = [
    "Aarav Sharma", "Priya Patel",
    "Rohan Mehta", "Ananya Shah",
    "Kabir Verma", "Isha Desai",
    "Arjun Joshi", "Meera Kapoor",
    "Vivaan Gupta", "Diya Rao",
    "Aditya Nair", "Sana Khan",
    "Reyansh Singh", "Aanya Malhotra",
    "Ishaan Jain", "Myra Iyer",
    "Krish Agarwal", "Sara Thomas",
    "Dev Malhotra", "Kiara Shah"
]

MEDICINES = [
    ("Medicine A", "Demo"),
    ("Medicine B", "Demo"),
    ("Medicine C", "Demo"),
    ("Medicine D", "Demo"),
    ("Medicine E", "Demo"),
    ("Medicine F", "Demo"),
    ("Medicine G", "Demo"),
    ("Medicine H", "Demo"),
    ("Medicine I", "Demo"),
    ("Medicine J", "Demo")
]

REFILL_INTERVALS = [
    30, 30, 15, 30, 60,
    30, 15, 30, 30, 60,
    30, 15, 30, 30, 60,
    30, 15, 30, 30, 60
]

DAYS_UNTIL_REFILL = [
    -3, -1, 0, 1, 2,
    3, 4, 5, 6, 7,
    8, 9, 10, 11, 12,
    -2, 0, 2, 5, 10
]


def seed_database():

    initialize_database()

    with get_connection() as connection:

        existing = connection.execute(
            "SELECT COUNT(*) FROM customers"
        ).fetchone()[0]

        if existing > 0:
            print("Dummy data already exists.")
            print("Skipping duplicate insertion.")
            return

        # Insert demo medicines
        medicine_ids = []

        for medicine_name, category in MEDICINES:

            cursor = connection.execute(
                """
                INSERT INTO medicines
                (medicine_name, category)
                VALUES (?, ?)
                """,
                (medicine_name, category)
            )

            medicine_ids.append(cursor.lastrowid)

        # Insert customers and their purchase histories
        today = date.today()

        for index, name in enumerate(CUSTOMERS):

            customer_number = index + 1

            # These are identifiers, not telephone numbers.
            dummy_number = f"TEST-NUMBER-{customer_number:04d}"

            # Some customers have not granted calling consent.
            consent = 0 if customer_number % 5 == 0 else 1

            cursor = connection.execute(
                """
                INSERT INTO customers
                (name, phone_number, preferred_language, call_consent)
                VALUES (?, ?, ?, ?)
                """,
                (
                    name,
                    dummy_number,
                    "English",
                    consent
                )
            )

            customer_id = cursor.lastrowid

            medicine_id = medicine_ids[index % len(medicine_ids)]

            interval = REFILL_INTERVALS[index]

            days_until = DAYS_UNTIL_REFILL[index]

            estimated_refill = (
                today + timedelta(days=days_until)
            )

            last_purchase = (
                estimated_refill - timedelta(days=interval)
            )

            # Insert purchase history
            connection.execute(
                """
                INSERT INTO purchase_history
                (customer_id, medicine_id, purchase_date, quantity)
                VALUES (?, ?, ?, ?)
                """,
                (
                    customer_id,
                    medicine_id,
                    last_purchase.isoformat(),
                    30
                )
            )

            # Insert configured refill schedule
            connection.execute(
                """
                INSERT INTO recurring_medicines
                (
                    customer_id,
                    medicine_id,
                    refill_interval_days,
                    next_estimated_refill,
                    active
                )
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    customer_id,
                    medicine_id,
                    interval,
                    estimated_refill.isoformat(),
                    1
                )
            )

    print("20 fictional customers inserted!")
    print("10 demo medicines inserted!")
    print("20 purchase records inserted!")
    print("20 refill schedules inserted!")


if __name__ == "__main__":
    seed_database()
