"""Learning and competency scoring contracts for Utilix."""


def score_scenario(answer, scenario):
    """Score one learner's scenario answer.

    Args:
        answer: Learner-selected exception type, cause, and action.
        scenario: Scenario definition containing the correct answers.

    Returns:
        A dictionary containing points, maximum points, and feedback.
    """
    raise NotImplementedError("Scenario scoring is not implemented yet.")


def summarise(results):
    """Summarise scenario results into a total score and competency level.

    Args:
        results: Sequence of scored scenario results.

    Returns:
        A dictionary containing totals, percentage, and level.
    """
    raise NotImplementedError("Learning result summaries are not implemented yet.")


def score_decision(learner_answer, explanation):
    """Score a learner's shadow decision against an explanation.

    Args:
        learner_answer: Mapping with cause_id, action_id, and treatment.
        explanation: Explanation output used as the expected answer.

    Returns:
        A dictionary containing points, maximum points, and feedback.
    """
    raise NotImplementedError("Shadow-decision scoring is not implemented yet.")
