import json
import logging
import ssl

import allure
import requests
import truststore
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

log = logging.getLogger(__name__)

HIDE_IN_REPORT = ["password", "token"]


class SystemCertAdapter(HTTPAdapter):
    """Trust the same certificates as Windows and the browser.

    Without this, requests fails with an SSL error behind a company proxy.
    """

    def init_poolmanager(self, *args, **kwargs):
        kwargs["ssl_context"] = truststore.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
        super().init_poolmanager(*args, **kwargs)


class BaseClient:
    service = ""

    def __init__(self, base_url, timeout, token=None):
        self.url = f"{base_url}/api/{self.service}"
        self.timeout = timeout
        self.session = requests.Session()
        if token:
            self.session.headers["Cookie"] = f"token={token}"

        # retry GET only, a repeated POST can create the same booking twice
        retry = Retry(
            total=2,
            backoff_factor=1,
            status_forcelist=[502, 503, 504],
            allowed_methods=["GET"],
            raise_on_status=False,
        )
        self.session.mount("https://", SystemCertAdapter(max_retries=retry))
        self.session.mount("http://", HTTPAdapter(max_retries=retry))

    def _send(self, method, path="/", **kwargs):
        response = self.session.request(
            method, f"{self.url}{path}", timeout=self.timeout, **kwargs
        )
        log.info("%s %s -> %s", method, response.url, response.status_code)
        self._add_to_report(method, response, kwargs.get("json"))
        return response

    @staticmethod
    def _add_to_report(method, response, body):
        body = dict(body or {})
        for field in HIDE_IN_REPORT:
            if field in body:
                body[field] = "***"

        details = (
            f"{method} {response.url}\n"
            f"Body: {json.dumps(body, indent=2)}\n\n"
            f"Status: {response.status_code}\n"
            f"{response.text[:3000]}"
        )
        name = f"{method} {response.request.path_url} - {response.status_code}"
        allure.attach(details, name, allure.attachment_type.TEXT)
