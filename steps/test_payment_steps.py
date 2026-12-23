from pytest_bdd import given, parsers, scenarios, then, when

from testdata.customers import CELL_NUMBERS
from validators.rules import is_option_eligible, is_selectable, validate_response

scenarios("../features/payment_methods.feature")


def find_method(body, method_type):
    for method in body["payment_methods"]:
        if method.get("type") == method_type:
            return method
    raise AssertionError(f"No payment method of type {method_type!r} in response: {body}")


@given(parsers.parse("a customer {situation}"), target_fixture="cell_number")
def given_customer(situation):
    return CELL_NUMBERS[situation]


@when("the checkout page requests the payment methods", target_fixture="result")
def when_request(api, cell_number):
    response = api.get_payment_methods(cell_number)
    try:
        body = response.json()
    except Exception:
        body = None
    errors = validate_response(response.status, body)
    return {"status_code": response.status, "body": body, "errors": errors}


@then("the response passes all validation rules")
def then_valid(result):
    assert not result["errors"], "Validation failed:\n" + "\n".join(result["errors"])


@then(parsers.parse("the response is rejected by rule {rule}"))
def then_rejected(result, rule):
    errors = result["errors"]
    assert any(error.startswith(f"{rule}:") for error in errors), (
        f"Expected a violation of rule {rule} but got: {errors}"
    )


@then("the online, wallet and credit payment methods are selectable")
def then_all_selectable(result):
    for method_type in ("online", "wallet", "bnpl"):
        method = find_method(result["body"], method_type)
        assert is_selectable(method), (
            f"R2: {method_type} should be selectable but "
            f"is_clickable was {method.get('is_clickable')!r}"
        )


@then("the credit payment method is not selectable")
def then_bnpl_not_selectable(result):
    method = find_method(result["body"], "bnpl")
    assert not is_selectable(method), (
        f"R2: bnpl should not be selectable but is_clickable was {method.get('is_clickable')!r}"
    )


@then(parsers.parse('the installment option "{title}" is not eligible'))
def then_option_not_eligible(result, title):
    bnpl = find_method(result["body"], "bnpl")
    option = next((o for o in bnpl["options"] if o["title"] == title), None)
    assert option is not None, f"Option {title!r} not found in bnpl options"
    assert not is_option_eligible(option), (
        f"R5: option {title!r} should be ineligible but is_active="
        f"{option.get('is_active')!r}, credit={option.get('credit')!r}"
    )