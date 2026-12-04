"""Knowledge-grounded copilot contracts for Utilix."""


def build_index(knowledge):
    """Build searchable text chunks from the loaded knowledge repository.

    Args:
        knowledge: Loaded technical, decision, scenario, and domain knowledge.

    Returns:
        A list of dictionaries containing chunk_id, source, and text.
    """
    raise NotImplementedError("Copilot indexing is not implemented yet.")


def retrieve(question, index, k=4):
    """Retrieve the most relevant knowledge chunks for a question.

    Args:
        question: User question to search for.
        index: Searchable chunks created by build_index.
        k: Maximum number of chunks to return.

    Returns:
        A ranked list of relevant knowledge chunk dictionaries.
    """
    raise NotImplementedError("Copilot retrieval is not implemented yet.")


def answer(question, knowledge, exception_row=None, readings=None):
    """Answer a question using retrieved knowledge and optional exception context.

    Args:
        question: User question to answer.
        knowledge: Loaded knowledge repository.
        exception_row: Optional selected exception record.
        readings: Optional readings used to explain the selected exception.

    Returns:
        A dictionary containing answer, sources, and used_llm.
    """
    raise NotImplementedError("Copilot answers are not implemented yet.")
