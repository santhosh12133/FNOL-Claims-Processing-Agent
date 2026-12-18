"""Regression tests for public request validation and upload cleanup."""

from io import BytesIO

import pytest

import app as web


@pytest.mark.parametrize("value", [42, ["report"], {"amount": 1}])
def test_text_endpoint_rejects_non_strings(value):
    response = web.app.test_client().post("/api/v1/claims/process-text", json={"text": value})
    assert response.status_code == 400
    assert response.json["error"]["code"] == "INVALID_TEXT"


def test_upload_is_removed_when_parsing_fails(monkeypatch):
    seen = []

    def reject(path, _name):
        seen.append(path)
        assert path.read_bytes() == b"invalid"
        raise ValueError("bad document")

    monkeypatch.setattr(web, "_process_document_response", reject)
    response = web.app.test_client().post(
        "/api/v1/claims/process-upload",
        data={"file": (BytesIO(b"invalid"), "claim.pdf")},
    )
    assert response.status_code == 422
    assert seen and not seen[0].exists()
