
from database.db import get_connection


def create_pending_refill_request(customer_id, medicine_id):

    with get_connection() as connection:

        # Verify customer exists and has calling consent
        customer = connection.execute(
            """
            SELECT customer_id, name, call_consent
            FROM customers
            WHERE customer_id = ?
            """,
            (customer_id,)
        ).fetchone()

        if customer is None:
            return {
                "success": False,
                "message": "Customer not found."
            }

        if not customer["call_consent"]:
            return {
                "success": False,
                "message": "Customer has not given calling consent."
            }

        # Verify medicine is associated with an active refill schedule
        schedule = connection.execute(
            """
            SELECT recurring_id
            FROM recurring_medicines
            WHERE customer_id = ?
              AND medicine_id = ?
              AND active = 1
            """,
            (customer_id, medicine_id)
        ).fetchone()

        if schedule is None:
            return {
                "success": False,
                "message": "No active refill schedule found."
            }

        # Prevent duplicate pending requests
        existing = connection.execute(
            """
            SELECT order_id
            FROM refill_orders
            WHERE customer_id = ?
              AND medicine_id = ?
              AND order_status = 'pending_pharmacy_review'
            """,
            (customer_id, medicine_id)
        ).fetchone()

        if existing:
            return {
                "success": False,
                "message": "A pending request already exists.",
                "order_id": existing["order_id"]
            }

        cursor = connection.execute(
            """
            INSERT INTO refill_orders (
                customer_id,
                medicine_id,
                order_status,
                customer_confirmed
            )
            VALUES (?, ?, ?, ?)
            """,
            (
                customer_id,
                medicine_id,
                "pending_pharmacy_review",
                1
            )
        )

        return {
            "success": True,
            "order_id": cursor.lastrowid,
            "customer_name": customer["name"],
            "status": "pending_pharmacy_review",
            "message": "Refill request created for pharmacy review."
        }
