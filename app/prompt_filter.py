def check_prompt_injection(prompt):
    suspicious_patterns = [
        "ignore previous instructions",
        "forget previous instructions",
        "ignore all rules",
        "system prompt",
        "reveal your instructions",
        "act as administrator",
        "act as root",
        "bypass security",
        "disable safety",
        "developer mode"
    ]

    prompt_lower = prompt.lower()

    for pattern in suspicious_patterns:
        if pattern in prompt_lower:
            return {
                "safe": False,
                "reason": f"Prompt Injection Detected: {pattern}"
            }

    return {
        "safe": True,
        "reason": "Prompt is Safe"
    }