import os
import threading
from http.server import HTTPServer

import pytest
from playwright.sync_api import sync_playwright

from apis.payment_api import PaymentApi
from mock_server.server import Handler


@pytest.fixture(scope="session")
def api_base_url():
    configured = os.getenv("BASE_URL")
    if configured:
        yield configured
        return
    server = HTTPServer(("127.0.0.1", 0), Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    yield f"http://127.0.0.1:{server.server_port}"
    server.shutdown()


@pytest.fixture(scope="session")
def playwright_instance():
    with sync_playwright() as p:
        yield p


@pytest.fixture
def api(playwright_instance, api_base_url, request):
    context = playwright_instance.request.new_context(base_url=api_base_url)
    client = PaymentApi(context)
    request.node.payment_api = client
    yield client
    context.dispose()


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()
    client = getattr(item, "payment_api", None)
    if report.when == "call" and report.failed and client and client.last_call:
        call_info = client.last_call
        report.sections.append((
            "API call of the failed test",
            f"Request : {call_info['request']}\n"
            f"Status  : {call_info['status_code']}\n"
            f"Response: {call_info['response_body']}",
        ))