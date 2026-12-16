from presidio_analyzer import AnalyzerEngine

analyzer = AnalyzerEngine()

# Built-in Presidio entities
PII_ENTITIES = [
    "EMAIL_ADDRESS",
    "PHONE_NUMBER",
    "PERSON",
    "CREDIT_CARD",
    "IP_ADDRESS",
    "URL",
    "DATE_TIME",
    "LOCATION"
]


def detect_pii(text):
    """
    Detect PII entities in text.
    """

    results = analyzer.analyze(
        text=text,
        language="en",
        entities=PII_ENTITIES
    )

    detected = []

    for result in results:
        detected.append({
            "entity": result.entity_type,
            "value": text[result.start:result.end]
        })

    return detected


def redact_pii(text):
    """
    Replace detected PII with placeholders.
    """

    results = analyzer.analyze(
        text=text,
        language="en",
        entities=PII_ENTITIES
    )

    redacted_text = text

    # Replace from end to beginning
    for result in sorted(results, key=lambda x: x.start, reverse=True):

        placeholder = f"[{result.entity_type}]"

        redacted_text = (
            redacted_text[:result.start]
            + placeholder
            + redacted_text[result.end:]
        )

    return redacted_text