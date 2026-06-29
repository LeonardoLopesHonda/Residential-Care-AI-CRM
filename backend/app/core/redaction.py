SENSITIVE_FIELDS = frozenset(
    {
        "resident_name",
        "date_of_birth",
        "medical_notes",
        "medications",
        "family_contact",
        "phone",
        "email",
        "address",
        "incident_description",
        "description",
        "witness_statement",
        "injury_details",
    }
)

REDACTED = "[REDACTED]"


def redact_sensitive_data(data: dict | list | str | None) -> dict | list | str | None:
    if data is None:
        return None
    if isinstance(data, str):
        return data
    if isinstance(data, list):
        return [redact_sensitive_data(item) if isinstance(item, (dict, list)) else item for item in data]
    if not isinstance(data, dict):
        return data

    result = {}
    for key, value in data.items():
        if key in SENSITIVE_FIELDS:
            result[key] = REDACTED
        elif isinstance(value, dict):
            result[key] = redact_sensitive_data(value)
        elif isinstance(value, list):
            result[key] = redact_sensitive_data(value)
        else:
            result[key] = value
    return result
