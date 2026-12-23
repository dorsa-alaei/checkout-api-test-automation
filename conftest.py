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
def api(playwright_instance, api_base_url):
    context = playwright_instance.request.new_context(base_url=api_base_url)
    yield PaymentApi(context)
    context.dispose()