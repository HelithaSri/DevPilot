def validate_requirements(text: str) -> tuple[bool, str]:
    required_sections = [
        "Overview",
        "Features",
        "API",
        "Data Model",
        "Validation",
        "Edge Cases",
    ]

    missing = [section for section in required_sections if section.lower() not in text.lower()]

    if missing:
        return False, f"Missing sections: {', '.join(missing)}"

    return True, "Requirements look valid."
