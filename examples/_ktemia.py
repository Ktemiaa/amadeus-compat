"""Tiny Ktemia REST client shared by the examples. Standard library only.

Every call sends X-API-Key and X-Ktemia-Client, retries once on
429 RATE_LIMIT_EXCEEDED after Retry-After, and raises KtemiaError with the
API's own error code for everything else.

API reference: https://www.ktemia.com/docs/api/
"""
from __future__ import annotations

import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

API = "https://api.ktemia.com"
CLIENT = "amadeus-compat-examples/0.1.0"


class KtemiaError(RuntimeError):
    def __init__(self, status: int, code: str, message: str):
        super().__init__(f"[{status}] {code}: {message}")
        self.status = status
        self.code = code


def _key() -> str:
    key = os.environ.get("KTEMIA_API_KEY")
    if not key:
        sys.exit("Set KTEMIA_API_KEY first. Free key: https://app.ktemia.com")
    return key


def _send(method: str, path: str, params: dict | None, body: dict | None) -> dict:
    url = API + path
    if params:
        url += "?" + urllib.parse.urlencode({k: v for k, v in params.items() if v is not None})
    data = json.dumps(body).encode() if body is not None else None
    request = urllib.request.Request(url, data=data, method=method)
    request.add_header("X-API-Key", _key())
    request.add_header("X-Ktemia-Client", CLIENT)
    request.add_header("Accept", "application/json")
    if data is not None:
        request.add_header("Content-Type", "application/json")
    with urllib.request.urlopen(request, timeout=60) as response:
        return json.load(response)


def call(method: str, path: str, params: dict | None = None, body: dict | None = None) -> dict:
    for attempt in (1, 2):
        try:
            return _send(method, path, params, body)
        except urllib.error.HTTPError as exc:
            try:
                error = json.load(exc).get("error") or {}
            except ValueError:
                error = {}
            code = error.get("code", "HTTP_ERROR")
            if exc.code == 429 and code == "RATE_LIMIT_EXCEEDED" and attempt == 1:
                time.sleep(float(exc.headers.get("Retry-After") or 1))
                continue
            raise KtemiaError(exc.code, code, error.get("message", exc.reason)) from None
    raise AssertionError("unreachable")


def get(path: str, **params) -> dict:
    return call("GET", path, params=params)


def post(path: str, body: dict) -> dict:
    return call("POST", path, body=body)
