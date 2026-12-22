
from agents.order_agent import create_pending_refill_request

from database.db import get_connection


with get_connection() as connection:

    customer = connection.execute(
        """
        SELECT customer_id, name
        FROM customers
        WHERE call_consent = 1
        LIMIT 1
        """
    ).fetchone()

    schedule = connection.execute(
        """
        SELECT medicine_id
        FROM recurring_medicines
        WHERE customer_id = ?
        AND active = 1
        """,
        (customer["customer_id"],)
    ).fetchone()


result = create_pending_refill_request(
    customer["customer_id"],
    schedule["medicine_id"]
)

print("\n========== ORDER AGENT TEST ==========")

print("Result:", result)
