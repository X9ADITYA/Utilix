"""Optional language-model integration contract for Utilix."""


def generate(system, prompt, max_tokens=300):
    """Generate grounded text when a supported provider is configured.

    Args:
        system: System instructions for the generation request.
        prompt: User-facing prompt content.
        max_tokens: Maximum number of tokens to generate.

    Returns:
        Generated text, or None when no key is set or generation fails.
    """
    raise NotImplementedError("Language-model integration is not implemented yet.")
