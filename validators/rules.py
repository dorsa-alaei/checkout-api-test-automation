VALID_TYPES = ("online", "wallet", "bnpl")
REQUIRED_METHOD_FIELDS = ("id", "type", "title", "is_clickable")


def is_int(value):
    # In Python, True is also an int, so exclude bool explicitly.
    return isinstance(value, int) and not isinstance(value, bool)


def check_body_status(body):
    """Body 'status' must be the int 200."""
    status = body.get("status")
    if status != 200:
        return [f"STATUS: body.status expected 200 but was {status!r}"]
    return []


def check_structure(body):
    """R1 and type checks for every payment method."""
    methods = body.get("payment_methods")
    if not isinstance(methods, list):
        return [f"R1: payment_methods must be an array but was {methods!r}"]
    errors = []
    for index, method in enumerate(methods):
        where = f"payment_methods[{index}]"
        if not isinstance(method, dict):
            errors.append(f"R1: {where} must be an object but was {method!r}")
            continue
        for field in REQUIRED_METHOD_FIELDS:
            if field not in method:
                errors.append(
                    f"R1: {where} is missing required field '{field}' "
                    f"(keys: {sorted(method)})"
                )
        if "id" in method and not is_int(method["id"]):
            errors.append(f"TYPES: {where}.id must be int but was {method['id']!r}")
        if "is_clickable" in method and not isinstance(method["is_clickable"], bool):
            errors.append(
                f"TYPES: {where}.is_clickable must be bool "
                f"but was {method['is_clickable']!r}"
            )
        if "type" in method and method["type"] not in VALID_TYPES:
            errors.append(
                f"TYPES: {where}.type must be one of {VALID_TYPES} "
                f"but was {method['type']!r}"
            )
    return errors