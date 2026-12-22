
from datetime import date, timedelta

from database.db import get_connection


def run_refill_detection_agent():

    today = date.today()
    upcoming_limit = today + timedelta(days=7)

    with get_connection() as connection:

        rows = connection.execute(
            """
            SELECT
                c.customer_id,
                c.name AS customer_name,
                c.phone_number,
                c.preferred_language,
                c.call_consent,

                m.medicine_id,
                m.medicine_name,

                r.recurring_id,
                r.refill_interval_days,
                r.next_estimated_refill

            FROM recurring_medicines r

            JOIN customers c
                ON r.customer_id = c.customer_id

            JOIN medicines m
                ON r.medicine_id = m.medicine_id

            WHERE
                r.active = 1
                AND c.call_consent = 1

            ORDER BY r.next_estimated_refill ASC
            """
        ).fetchall()

    calling_list = []

    for row in rows:

        refill_date = date.fromisoformat(
            row["next_estimated_refill"]
        )

        days_remaining = (refill_date - today).days

        if days_remaining < 0:
            priority = "OVERDUE"

        elif days_remaining == 0:
            priority = "DUE TODAY"

        elif refill_date <= upcoming_limit:
            priority = "UPCOMING"

        else:
            continue

        calling_list.append({
            "customer_id": row["customer_id"],
            "customer_name": row["customer_name"],
            "dummy_identifier": row["phone_number"],
            "medicine_id": row["medicine_id"],
            "medicine_name": row["medicine_name"],
            "refill_date": refill_date.isoformat(),
            "days_remaining": days_remaining,
            "priority": priority,
            "preferred_language": row["preferred_language"]
        })

    calling_list.sort(
        key=lambda item: item["days_remaining"]
    )

    return {
        "checked_on": today.isoformat(),
        "total_eligible_calls": len(calling_list),
        "calling_list": calling_list
    }


if __name__ == "__main__":

    result = run_refill_detection_agent()

    print("\n========== REFILL DETECTION ==========")

    print("Checked on:", result["checked_on"])

    print(
        "Eligible simulated calls:",
        result["total_eligible_calls"]
    )

    for customer in result["calling_list"]:

        print("\n--------------------------------")

        print("Customer:", customer["customer_name"])
        print("Medicine:", customer["medicine_name"])
        print("Priority:", customer["priority"])
        print("Estimated refill:", customer["refill_date"])
        print("Days remaining:", customer["days_remaining"])
        print("Identifier:", customer["dummy_identifier"])

    print("\nDetection completed.")
