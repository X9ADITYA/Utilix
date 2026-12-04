"""Scoring helpers for guided and shadow learning."""


def score_scenario(answer, scenario):
    """Score exception type, cause, and action for one learning scenario."""
    expected = scenario["correct"]
    keys = (
        ("exception_type", expected["exception_type"], "Exception type"),
        ("cause_id", expected["cause_id"], "Likely cause"),
        ("action_id", expected["action_id"], "Best action"),
    )
    points = 0
    feedback = []
    for key, expected, label in keys:
        actual = answer.get(key)
        correct = actual == expected
        if key == "cause_id" and expected == "ACCESS" and scenario["id"] == "S1":
            correct = actual in ("ACCESS", "COMMS", "SKIPPED")
        elif key == "cause_id" and expected == "LEAK_OR_LOAD" and scenario["id"] == "S6":
            correct = actual in ("LEAK_OR_LOAD", "METER_FAULT")
        points += int(correct)
        feedback.append(
            f"{label}: {'correct' if correct else f'check {expected}'}."
        )
    return {"points": int(points), "max_points": 3, "feedback": feedback}


def summarise(results):
    """Summarise scenario scores and assign the documented competency level."""
    total = sum(int(result["points"]) for result in results)
    maximum = sum(int(result.get("max_points", 3)) for result in results)
    percent = 100.0 * total / maximum if maximum else 0.0
    level = "Beginner" if percent < 50 else "Practitioner" if percent < 80 else "Ready"
    return {"total": total, "max": maximum, "percent": percent, "level": level}


def score_decision(learner_answer, explanation):
    """Compare a learner's cause, action, and treatment to explanation facts."""
    expected_cause = next(
        (cause["id"] for cause in explanation["causes"] if cause["likelihood"] == "Most likely"),
        None,
    )
    recommended = next(
        (action for action in explanation["actions"] if action.get("recommended")),
        None,
    )
    expected_action = recommended["id"] if recommended else None
    expected_treatment = recommended["bill_treatment"] if recommended else None
    comparisons = (
        ("cause_id", expected_cause, "Cause"),
        ("action_id", expected_action, "Action"),
        ("treatment", expected_treatment, "Billing treatment"),
    )
    points = 0
    feedback = []
    for key, expected, label in comparisons:
        actual = learner_answer.get(key)
        correct = actual == expected
        expected_text = str(expected)
        if key == "cause_id" and expected is None:
            allowed = {cause["id"] for cause in explanation["causes"]}
            correct = actual in allowed
            if "LEAK_OR_LOAD" in allowed and "METER_FAULT" in allowed:
                correct = actual in ("LEAK_OR_LOAD", "METER_FAULT")
            expected_text = ", ".join(sorted(allowed))
            if "LEAK_OR_LOAD" in allowed and "METER_FAULT" in allowed:
                expected_text = "LEAK_OR_LOAD or METER_FAULT"
        points += int(correct)
        if not correct:
            feedback.append(f"{label}: the best answer is {expected_text}.")
    return {"points": int(points), "max_points": 3, "feedback": feedback}
