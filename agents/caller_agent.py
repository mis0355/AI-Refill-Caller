from database.db import get_connection

from agents.refill_detection_agent import (
    run_refill_detection_agent
)

from agents.customer_agent import (
    classify_customer_response
)

from agents.order_agent import (
    create_pending_refill_request
)


def run_simulated_call(customer_id, customer_response):

    # 1. Verify customer eligibility
    detection_result = run_refill_detection_agent()

    customer_record = next(
        (
            item for item in detection_result["calling_list"]
            if item["customer_id"] == customer_id
        ),
        None
    )

    if customer_record is None:
        return {
            "success": False,
            "message": (
                "Customer is not eligible for a simulated call. "
                "Check refill eligibility and calling consent."
            )
        }

    customer_name = customer_record["customer_name"]
    medicine_name = customer_record["medicine_name"]
    medicine_id = customer_record["medicine_id"]

    # 2. Prepare greeting
    greeting = (
        f"Hello {customer_name}. "
        f"This is your pharmacy refill assistant. "
        f"Our records estimate that your refill for "
        f"{medicine_name} may be due. "
        f"Would you like to request a refill?"
    )

    # 3. Classify customer response
    classification = classify_customer_response(
        customer_response
    )

    intent = classification["intent"]
    action = classification["action"]

    order_result = None

    # 4. Execute the appropriate action
    if action == "create_pending_request":

        order_result = create_pending_refill_request(
            customer_id,
            medicine_id
        )

        if order_result["success"]:
            call_status = "refill_request_created"
        else:
            call_status = "refill_request_failed"

    elif action == "stop_future_calls":

        with get_connection() as connection:
            connection.execute(
                """
                UPDATE customers
                SET call_consent = 0
                WHERE customer_id = ?
                """,
                (customer_id,)
            )

        call_status = "completed"

    elif action == "schedule_follow_up":
        call_status = "follow_up_requested"

    elif action == "ask_clarification":
        call_status = "needs_clarification"

    else:
        call_status = "completed"

    # 5. Build conversation transcript
    transcript = (
        f"ASSISTANT: {greeting}\n"
        f"CUSTOMER: {customer_response}\n"
        f"INTENT: {intent}\n"
        f"ACTION: {action}"
    )

    if order_result:
        transcript += (
            f"\nORDER RESULT: {order_result['message']}"
        )

    # 6. Save call record
    with get_connection() as connection:
        connection.execute(
            """
            INSERT INTO call_logs (
                customer_id,
                call_status,
                customer_response,
                transcript
            )
            VALUES (?, ?, ?, ?)
            """,
            (
                customer_id,
                call_status,
                customer_response,
                transcript
            )
        )

    # 7. Return result
    return {
        "success": True,
        "customer_name": customer_name,
        "medicine_name": medicine_name,
        "greeting": greeting,
        "customer_response": customer_response,
        "intent": intent,
        "action": action,
        "call_status": call_status,
        "order_result": order_result,
        "message": classification["message"],
        "transcript": transcript
    }


if __name__ == "__main__":
    print(
        "Caller Agent is ready. "
        "Run test_caller_agent.py to test a simulated call."
    )
