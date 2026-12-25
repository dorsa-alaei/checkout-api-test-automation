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
        if "title" in method and not isinstance(method["title"], str):
            errors.append(f"TYPES: {where}.title must be string but was {method['title']!r}")
        if "description" in method and not isinstance(method["description"], str):
            errors.append(
                f"TYPES: {where}.description must be string but was {method['description']!r}"
            )            
        if "type" in method and method["type"] not in VALID_TYPES:
            errors.append(
                f"TYPES: {where}.type must be one of {VALID_TYPES} "
                f"but was {method['type']!r}"
            )
    return errors
VALID_PRICE_TYPES = ("CASH_PRICE", "CREDIT_PRICE")


def get_methods(body):
    methods = body.get("payment_methods")
    return methods if isinstance(methods, list) else []


def get_bnpl_methods(body):
    return [
        (index, method)
        for index, method in enumerate(get_methods(body))
        if isinstance(method, dict) and method.get("type") == "bnpl"
    ]


def is_selectable(method):
    """R2: selectable only if is_clickable is exactly True."""
    return method.get("is_clickable") is True


def is_option_eligible(option):
    """R5: eligible only if is_active is True AND credit > 0."""
    credit = option.get("credit")
    return option.get("is_active") is True and is_int(credit) and credit > 0


def check_source_id(body):
    """R3: wallet and bnpl need an int source_id."""
    errors = []
    for index, method in enumerate(get_methods(body)):
        if not isinstance(method, dict):
            continue
        if method.get("type") in ("wallet", "bnpl") and not is_int(method.get("source_id")):
            errors.append(
                f"R3: payment_methods[{index}] (type={method.get('type')!r}) "
                f"needs an int source_id but was {method.get('source_id')!r}"
            )
    return errors


def check_bnpl_options(body):
    """R4: bnpl needs an options array; empty only if not clickable."""
    errors = []
    for index, method in get_bnpl_methods(body):
        where = f"payment_methods[{index}]"
        options = method.get("options")
        if not isinstance(options, list):
            errors.append(f"R4: {where} (bnpl) needs an options array but was {options!r}")
        elif not options and is_selectable(method):
            errors.append(f"R4: {where} (bnpl) is clickable but options is empty")
    return errors


def check_default_option(body):
    """R6: exactly one eligible option has is_default = true."""
    errors = []
    for index, method in get_bnpl_methods(body):
        options = method.get("options")
        if not isinstance(options, list):
            continue
        eligible = [o for o in options if isinstance(o, dict) and is_option_eligible(o)]
        if not eligible:
            continue
        defaults = [o.get("source_id") for o in eligible if o.get("is_default") is True]
        if len(defaults) != 1:
            errors.append(
                f"R6: payment_methods[{index}] (bnpl) must have exactly one eligible "
                f"default option but had {len(defaults)} (default source_ids: {defaults})"
            )
    return errors


def check_price_type(body):
    """R7: price_type is CASH_PRICE or CREDIT_PRICE (case-sensitive)."""
    errors = []
    for index, method in get_bnpl_methods(body):
        options = method.get("options")
        if not isinstance(options, list):
            continue
        for o_index, option in enumerate(options):
            if isinstance(option, dict) and option.get("price_type") not in VALID_PRICE_TYPES:
                errors.append(
                    f"R7: payment_methods[{index}].options[{o_index}] price_type must be "
                    f"one of {VALID_PRICE_TYPES} but was {option.get('price_type')!r}"
                )
    return errors

REQUIRED_OPTION_FIELDS = (
    "source_id", "title", "credit", "is_active", "is_default", "price_type",
)


def check_option_structure(body):
    """Option contract: required fields and their types (price_type value is R7)."""
    errors = []
    for index, method in get_bnpl_methods(body):
        options = method.get("options")
        if not isinstance(options, list):
            continue
        for o_index, option in enumerate(options):
            where = f"payment_methods[{index}].options[{o_index}]"
            if not isinstance(option, dict):
                errors.append(f"OPTION: {where} must be an object but was {option!r}")
                continue
            for field in REQUIRED_OPTION_FIELDS:
                if field not in option:
                    errors.append(
                        f"OPTION: {where} is missing required field '{field}' "
                        f"(keys: {sorted(option)})"
                    )
            for field in ("source_id", "credit"):
                if field in option and not is_int(option[field]):
                    errors.append(
                        f"TYPES: {where}.{field} must be int but was {option[field]!r}"
                    )
            for field in ("is_active", "is_default"):
                if field in option and not isinstance(option[field], bool):
                    errors.append(
                        f"TYPES: {where}.{field} must be bool but was {option[field]!r}"
                    )
            if "title" in option and not isinstance(option["title"], str):
                errors.append(f"TYPES: {where}.title must be string but was {option['title']!r}")
    return errors


def validate_all(body):
    """Run every rule and return the list of all violations."""
    if not isinstance(body, dict):
        return [f"STATUS: response body must be a JSON object but was {body!r}"]
    return (
        check_body_status(body)
        + check_structure(body)
        + check_source_id(body)
        + check_bnpl_options(body)
        + check_default_option(body)
        + check_price_type(body)
        + check_option_structure(body)        
    )

def check_http_status(status_code):
    """The HTTP call itself must succeed with 200."""
    if status_code != 200:
        return [f"HTTP: expected status code 200 but was {status_code}"]
    return []


def validate_response(status_code, body):
    """Check the HTTP status first; validate the body only if the call succeeded."""
    http_errors = check_http_status(status_code)
    if http_errors:
        return http_errors
    return validate_all(body)