
import re


def classify_customer_response(response: str) -> dict:

    if not response or not response.strip():
        return {
            "intent": "unclear",
            "action": "ask_clarification",
            "message": "No response was detected."
        }

    text = response.lower().strip()
    text = re.sub(r"[^\w\s']", " ", text)
    text = re.sub(r"\s+", " ", text)

    # 1. Customer asks not to be contacted again
    do_not_contact = [
        "do not call",
        "don't call",
        "stop calling",
        "remove me",
        "never contact",
        "do not contact"
    ]

    if any(phrase in text for phrase in do_not_contact):
        return {
            "intent": "do_not_contact",
            "action": "stop_future_calls",
            "message": "Customer requested no further calls."
        }

    # 2. Customer requests a later call
    call_later = [
        "call me later",
        "call later",
        "call me tomorrow",
        "call tomorrow",
        "call me next week",
        "next week",
        "not now",
        "busy right now"
    ]

    if any(phrase in text for phrase in call_later):
        return {
            "intent": "call_later",
            "action": "schedule_follow_up",
            "message": "Customer requested a follow-up."
        }

    # 3. Customer still has medicine
    still_has_medicine = [
        "still have",
        "have enough",
        "already have",
        "not finished",
        "plenty left",
        "medicine left"
    ]

    if any(phrase in text for phrase in still_has_medicine):
        return {
            "intent": "medicine_available",
            "action": "no_refill_request",
            "message": "Customer says medicine is still available."
        }

    # 4. Customer explicitly requests a refill
    refill_yes = [
        "yes",
        "yeah",
        "yep",
        "need a refill",
        "i need it",
        "please refill",
        "send a refill",
        "prepare my refill",
        "i want a refill"
    ]

    if (
        text in ["yes", "yeah", "yep", "sure", "okay", "ok"]
        or any(phrase in text for phrase in refill_yes[3:])
    ):
        return {
            "intent": "refill_requested",
            "action": "create_pending_request",
            "message": "Customer expressed interest in a refill."
        }

    # 5. Customer declines
    decline = [
        "no",
        "no thanks",
        "don't need",
        "do not need",
        "not interested",
        "don't want",
        "do not want",
        "skip this refill"
    ]

    if (
        text in ["no", "no thanks", "no thank you"]
        or any(phrase in text for phrase in decline[2:])
    ):
        return {
            "intent": "declined",
            "action": "close_without_order",
            "message": "Customer declined the refill."
        }

    # 6. Unknown response
    return {
        "intent": "unclear",
        "action": "ask_clarification",
        "message": "Customer response needs clarification."
    }


if __name__ == "__main__":

    test_responses = [
        "Yes, I need a refill.",
        "I still have enough medicine.",
        "Call me next week.",
        "No, I don't need it.",
        "Please stop calling me.",
        "I didn't understand."
    ]

    print("\n========== CUSTOMER RESPONSE TEST ==========")

    for response in test_responses:

        result = classify_customer_response(response)

        print("\nCustomer:", response)
        print("Intent:", result["intent"])
        print("Action:", result["action"])
