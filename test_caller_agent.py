
from agents.caller_agent import run_simulated_call

from agents.refill_detection_agent import (
    run_refill_detection_agent
)

from database.db import get_connection


# Find an eligible customer without an existing pending request
detection = run_refill_detection_agent()

selected_customer = None

with get_connection() as connection:

    for customer in detection["calling_list"]:

        existing = connection.execute(
            """
            SELECT order_id
            FROM refill_orders
            WHERE customer_id = ?
              AND medicine_id = ?
              AND order_status = 'pending_pharmacy_review'
            """,
            (
                customer["customer_id"],
                customer["medicine_id"]
            )
        ).fetchone()

        if existing is None:
            selected_customer = customer
            break


if selected_customer is None:

    print("No eligible customer available for this test.")

else:

    print("\n========== CALLER AGENT TEST ==========")

    print(
        "Selected customer:",
        selected_customer["customer_name"]
    )

    # Simulate a customer asking for a refill
    result = run_simulated_call(
        customer_id=selected_customer["customer_id"],
        customer_response="Yes, I need a refill."
    )

    print("\nCALL RESULT")

    for key, value in result.items():
        print(f"{key}: {value}")
