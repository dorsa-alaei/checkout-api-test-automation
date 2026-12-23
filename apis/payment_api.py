from playwright.sync_api import APIRequestContext, APIResponse


class PaymentApi:
    """The only place that sends HTTP requests to the payment endpoint."""

    def __init__(self, request: APIRequestContext):
        self.request = request
        self.last_call = {}

    def get_payment_methods(self, cell_number: str) -> APIResponse:
        response = self.request.get("/payment/", params={"CellNumber": cell_number})
        self.last_call = {
            "request": f"GET /payment/?CellNumber={cell_number}",
            "status_code": response.status,
            "response_body": response.text(),
        }
        return response