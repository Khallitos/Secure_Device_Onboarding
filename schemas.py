"""Simple JSON schema validation for device messages.

This module provides a lightweight, dependency-free validator for the JSON
messages exchanged between the industrial device and the management server.
For production use, consider the `jsonschema` library.
"""


HELLO_SCHEMA = {
    "type": dict,
    "required": ["device_id", "operation"],
    "properties": {
        "device_id": {"type": str},
        "operation": {"type": str, "enum": ["hello"]},
        "capabilities": {"type": list, "items": {"type": str}},
    },
}


SET_CONFIG_SCHEMA = {
    "type": dict,
    "required": ["device_id", "operation", "config"],
    "properties": {
        "device_id": {"type": str},
        "operation": {"type": str, "enum": ["set_config"]},
        "config": {
            "type": dict,
            "required": ["vlan_id", "macsec_enabled", "tsn_profile"],
            "properties": {
                "vlan_id": {"type": int},
                "macsec_enabled": {"type": bool},
                "tsn_profile": {"type": str},
            },
        },
    },
}


def validate(data, schema):
    """Validate a Python object against a simple schema dictionary.

    Returns None if valid, or a human-readable error string if invalid.
    """
    if not isinstance(data, schema["type"]):
        return f"Expected {schema['type'].__name__}, got {type(data).__name__}"

    for key in schema.get("required", []):
        if key not in data:
            return f"Missing required field: '{key}'"

    for key, prop_schema in schema.get("properties", {}).items():
        if key not in data:
            continue

        value = data[key]
        expected_type = prop_schema["type"]
        if not isinstance(value, expected_type):
            return f"Field '{key}' must be of type {expected_type.__name__}"

        if "enum" in prop_schema and value not in prop_schema["enum"]:
            return f"Field '{key}' must be one of {prop_schema['enum']}"

        if expected_type is list and "items" in prop_schema:
            item_schema = prop_schema["items"]
            for idx, item in enumerate(value):
                if not isinstance(item, item_schema["type"]):
                    return f"Item {idx} of '{key}' must be of type {item_schema['type'].__name__}"

        if expected_type is dict:
            nested_error = validate(value, prop_schema)
            if nested_error:
                return f"Field '{key}': {nested_error}"

    return None
