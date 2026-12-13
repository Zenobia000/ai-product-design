import io
import json
import socket
from dataclasses import replace
from email.message import Message
from unittest.mock import Mock
from urllib.error import HTTPError, URLError

import pytest

from app.agents.open_design_client import (
    APIError,
    ConfigurationError,
    InvalidPrototype,
    OpenDesignClient,
    OpenDesignConfig,
    PollTimeout,
    ProtocolError,
    RequestTimeout,
    RunTerminated,
    SubmissionDisabled,
    TransportError,
    build_design_task,
)

RUN_ID = "run-abc"
PROJECT_ID = "insightdock-prototypes"
REPORT = "三位測試者找不到報告匯出按鈕，並回到首頁重新搜尋。"
HTML = "<!doctype html><html><body><h1>方案 A、B、C</h1></body></html>"
ENTRY = "方案 設計/index.html"


class Response(io.BytesIO):
    def __init__(self, status, body, content_type="application/json"):
        super().__init__(body)
        self.status = status
        self.headers = Message()
        self.headers["Content-Type"] = content_type


def json_response(payload, status=200):
    return Response(status, json.dumps(payload).encode("utf-8"))


def run_response(status="succeeded", **fields):
    payload = {
        "id": RUN_ID,
        "projectId": PROJECT_ID,
        "status": status,
    }
    if status == "succeeded":
        payload.update(deliverableValid=True, deliverableEntryFile=ENTRY)
    payload.update(fields)
    return json_response(payload)


def api_error(status, code, detail="daemon diagnostic"):
    body = json.dumps({"error": {"code": code, "message": detail}}).encode("utf-8")
    return HTTPError("http://127.0.0.1", status, "", Message(), io.BytesIO(body))


class FakeClock:
    def __init__(self):
        self.now = 0
        self.sleeps = []

    def clock(self):
        return self.now

    def sleep(self, seconds):
        self.sleeps.append(seconds)
        self.now += seconds


@pytest.fixture(autouse=True)
def offline_and_deterministic_environment(monkeypatch):
    def deny_network(*args, **kwargs):
        raise AssertionError("Mock HTTP tests must not open a network connection")

    monkeypatch.setattr(socket, "create_connection", deny_network)
    monkeypatch.setattr(socket.socket, "connect", deny_network)
    keys = (
        "OD_BASE_URL", "OD_PROJECT_ID", "OD_AGENT_ID", "OD_API_TOKEN", "OD_MODEL",
        "OD_WORKSPACE_ID", "OD_WORKSPACE_MEMBER_ID", "OD_REQUEST_TIMEOUT_SECONDS",
        "OD_POLL_TIMEOUT_SECONDS", "OD_POLL_INTERVAL_SECONDS", "OD_ALLOW_SUBMISSION",
        "OD_BYOK_PROTOCOL", "OD_BYOK_API_KEY", "OD_BYOK_BASE_URL", "OD_BYOK_API_VERSION",
        "OD_BYOK_REQUIRES_API_KEY",
    )
    for key in keys:
        monkeypatch.delenv(key, raising=False)


@pytest.fixture
def setup_client():
    opener = Mock()
    time = FakeClock()
    config = OpenDesignConfig(
        project_id=PROJECT_ID,
        base_url="http://open-design.test:7456/",
        agent_id="opencode",
        api_token="mock-daemon-token",
        workspace_id="team-1",
        workspace_member_id="member-2",
        request_timeout=10,
        poll_timeout=5,
        poll_interval=2,
        allow_submission=True,
    )
    client = OpenDesignClient(config, opener=opener, clock=time.clock, sleep=time.sleep)
    return client, opener, time


def test_submit_poll_and_download_multiple_prototypes(setup_client):
    client, opener, time = setup_client
    opener.open.side_effect = [
        json_response({
            "runId": RUN_ID, "clientRequestId": "report-123",
            "conversationId": "conv-1", "assistantMessageId": "msg-1",
        }, status=202),
        run_response("queued"),
        run_response("running"),
        run_response(),
        Response(200, HTML.encode("utf-8"), "text/html; charset=utf-8"),
    ]
    accepted = client.submit_report(REPORT, client_request_id="report-123")
    assert (accepted.run_id, accepted.client_request_id) == (RUN_ID, "report-123")
    assert (accepted.conversation_id, accepted.assistant_message_id) == ("conv-1", "msg-1")
    assert opener.open.call_count == 1

    result = client.wait_for_prototype(accepted.run_id)
    assert result.html == HTML
    assert result.entry_file == ENTRY
    assert result.run.status == "succeeded"
    assert result.run.deliverable_valid is True
    assert time.sleeps == [2, 2]

    calls = opener.open.call_args_list
    requests = [call.args[0] for call in calls]
    assert [request.get_method() for request in requests] == ["POST", "GET", "GET", "GET", "GET"]
    assert requests[0].full_url == "http://open-design.test:7456/api/runs"
    assert [request.full_url for request in requests[1:4]] == [
        f"http://open-design.test:7456/api/runs/{RUN_ID}",
    ] * 3
    assert requests[4].full_url.endswith(
        f"/api/projects/{PROJECT_ID}/files/%E6%96%B9%E6%A1%88%20%E8%A8%AD%E8%A8%88/index.html"
    )
    for request in requests:
        headers = {name.lower(): value for name, value in request.header_items()}
        assert headers["authorization"] == "Bearer mock-daemon-token"
        assert headers["x-od-workspace-id"] == "team-1"
        assert headers["x-od-workspace-member-id"] == "member-2"

    payload = json.loads(requests[0].data)
    assert set(payload) == {"projectId", "agentId", "message", "clientRequestId"}
    assert payload["projectId"] == PROJECT_ID
    assert payload["agentId"] == "opencode"
    assert payload["clientRequestId"] == "report-123"
    assert REPORT in payload["message"]
    assert "3 個" in payload["message"]
    assert "index.html" in payload["message"]
    assert [call.kwargs["timeout"] for call in calls] == [10, 5, 3, 1, 1]


def test_env_and_mock_byok_payload(monkeypatch):
    for name, value in {
        "OD_PROJECT_ID": PROJECT_ID,
        "OD_AGENT_ID": "byok-opencode",
        "OD_API_TOKEN": "mock-daemon-token",
        "OD_MODEL": "mock-model",
        "OD_BYOK_PROTOCOL": "ollama",
        "OD_BYOK_BASE_URL": "http://provider.test:11434/",
        "OD_BYOK_REQUIRES_API_KEY": "false",
        "OD_ALLOW_SUBMISSION": "1",
        "OD_REQUEST_TIMEOUT_SECONDS": "3.5",
    }.items():
        monkeypatch.setenv(name, value)
    config = OpenDesignConfig.from_env()
    opener = Mock()
    opener.open.return_value = json_response({"runId": RUN_ID}, status=202)

    accepted = OpenDesignClient(config, opener=opener).submit_report(REPORT, alternatives=2)
    request = opener.open.call_args.args[0]
    payload = json.loads(request.data)

    assert config.base_url == "http://127.0.0.1:7456"
    assert opener.open.call_args.kwargs["timeout"] == 3.5
    assert len(accepted.client_request_id) == 32
    assert accepted.client_request_id == payload["clientRequestId"]
    assert "2 個" in payload["message"]
    assert payload["agentId"] == "byok-opencode"
    assert payload["model"] == "mock-model"
    assert payload["byokProvider"] == {
        "protocol": "ollama",
        "apiKey": "",
        "baseUrl": "http://provider.test:11434",
        "model": "mock-model",
        "requiresApiKey": False,
    }
    assert "mock-daemon-token" not in repr(config)


@pytest.mark.parametrize(("name", "value"), [
    ("OD_POLL_TIMEOUT_SECONDS", "NaN"),
    ("OD_POLL_INTERVAL_SECONDS", "0"),
    ("OD_REQUEST_TIMEOUT_SECONDS", "-1"),
    ("OD_BASE_URL", "https://user:pass@open-design.test"),
    ("OD_WORKSPACE_ID", "missing-member-id"),
    ("OD_ALLOW_SUBMISSION", "yes"),
])
def test_invalid_configuration(monkeypatch, name, value):
    monkeypatch.setenv("OD_PROJECT_ID", PROJECT_ID)
    monkeypatch.setenv(name, value)
    with pytest.raises(ConfigurationError):
        OpenDesignConfig.from_env()


def test_env_rejects_missing_project(monkeypatch):
    with pytest.raises(ConfigurationError, match="OD_PROJECT_ID"):
        OpenDesignConfig.from_env()


def test_default_blocks_submission_before_http(setup_client):
    _, opener, _ = setup_client
    client = OpenDesignClient(OpenDesignConfig(project_id=PROJECT_ID), opener=opener)
    with pytest.raises(SubmissionDisabled):
        client.submit_report(REPORT)
    opener.open.assert_not_called()


def test_byok_requires_explicit_model_before_http(monkeypatch):
    for name, value in {
        "OD_PROJECT_ID": PROJECT_ID, "OD_AGENT_ID": "byok-opencode",
        "OD_ALLOW_SUBMISSION": "1", "OD_MODEL": "default",
        "OD_BYOK_PROTOCOL": "ollama", "OD_BYOK_REQUIRES_API_KEY": "0",
    }.items():
        monkeypatch.setenv(name, value)
    opener = Mock()
    with pytest.raises(ConfigurationError, match="OD_MODEL"):
        OpenDesignClient(OpenDesignConfig.from_env(), opener=opener).submit_report(REPORT)
    opener.open.assert_not_called()


@pytest.mark.parametrize("report,count", [("", 3), (" ", 3), ({}, 3), (REPORT, 1), (REPORT, 6)])
def test_design_task_rejects_invalid_input(report, count):
    with pytest.raises(ValueError):
        build_design_task(report, alternatives=count)


def test_submit_timeout_exposes_request_id_and_does_not_retry(setup_client):
    client, opener, _ = setup_client
    opener.open.side_effect = [
        URLError(TimeoutError("socket timed out")),
        json_response({"runId": RUN_ID, "reused": True}, status=202),
    ]

    with pytest.raises(RequestTimeout) as failure:
        client.submit_report(REPORT)
    request_id = failure.value.client_request_id
    assert request_id
    assert failure.value.run_id is None
    assert opener.open.call_count == 1
    accepted = client.submit_report(REPORT, client_request_id=request_id)
    assert accepted.run_id == RUN_ID
    assert opener.open.call_args_list[0].args[0].data == opener.open.call_args_list[1].args[0].data


def test_submit_does_not_accept_http_200(setup_client):
    client, opener, _ = setup_client
    opener.open.return_value = json_response({"runId": RUN_ID})
    with pytest.raises(ProtocolError, match="Expected HTTP 202") as failure:
        client.submit_report(REPORT, client_request_id="stable")
    assert failure.value.client_request_id == "stable"


@pytest.mark.parametrize("payload", [{"id": RUN_ID}, {"runId": "../abc"}, {"runId": RUN_ID, "clientRequestId": "other"}])
def test_submit_rejects_unusable_acknowledgment(setup_client, payload):
    client, opener, _ = setup_client
    opener.open.return_value = json_response(payload, status=202)
    with pytest.raises(ProtocolError) as failure:
        client.submit_report(REPORT, client_request_id="stable")
    assert failure.value.client_request_id == "stable"


@pytest.mark.parametrize(
    ("status", "error_code"), [(400, "VALIDATION_FAILED"), (401, "UNAUTHORIZED"),
    (403, "FORBIDDEN"), (409, "CONFLICT"), (503, "UPSTREAM_UNAVAILABLE")],
)
def test_submit_structured_http_errors_are_not_retried(setup_client, status, error_code):
    client, opener, _ = setup_client
    opener.open.side_effect = api_error(status, error_code, "mock-daemon-token")
    with pytest.raises(APIError) as failure:
        client.submit_report(REPORT, client_request_id="stable")
    assert failure.value.status_code == status
    assert failure.value.error_code == error_code
    assert failure.value.client_request_id == "stable"
    assert "mock-daemon-token" not in str(failure.value)
    opener.open.assert_called_once()


def test_poll_timeout_preserves_run_and_bounds_each_wait(setup_client):
    client, opener, time = setup_client
    opener.open.side_effect = [run_response("running") for _ in range(3)]

    with pytest.raises(PollTimeout) as failure:
        client.wait_for_prototype(RUN_ID)

    assert failure.value.run_id == RUN_ID
    assert failure.value.last_status == "running"
    assert time.now == 5
    assert time.sleeps == [2, 2, 1]
    assert [call.kwargs["timeout"] for call in opener.open.call_args_list] == [5, 3, 1]


def test_poll_retries_temporary_get_errors(setup_client):
    client, opener, _ = setup_client
    opener.open.side_effect = [
        URLError(TimeoutError("socket timed out")),
        api_error(503, "UPSTREAM_UNAVAILABLE"),
        run_response(),
        Response(200, HTML.encode("utf-8"), "text/html"),
    ]
    assert client.wait_for_prototype(RUN_ID).html == HTML
    assert all(call.args[0].get_method() == "GET" for call in opener.open.call_args_list)


def test_get_run_supports_read_only_lookup_and_transport_error(setup_client):
    client, opener, _ = setup_client
    client = OpenDesignClient(replace(client.config, allow_submission=False), opener=opener)
    opener.open.side_effect = [run_response("queued"), URLError("not connected")]
    assert client.get_run(RUN_ID).status == "queued"
    with pytest.raises(TransportError) as failure:
        client.get_run(RUN_ID)
    assert failure.value.run_id == RUN_ID


def test_truncated_response_is_a_transport_error(setup_client):
    client, opener, _ = setup_client
    response = run_response("running")
    response.headers["Content-Length"] = str(len(response.getvalue()) + 40)
    opener.open.return_value = response
    with pytest.raises(TransportError, match="incomplete HTTP response"):
        client.get_run(RUN_ID)


def test_late_success_does_not_trigger_download(setup_client):
    client, opener, time = setup_client

    def delayed_success(request, timeout):
        time.now += timeout + 1
        return run_response()

    opener.open.side_effect = delayed_success
    with pytest.raises(PollTimeout) as failure:
        client.wait_for_prototype(RUN_ID)
    assert failure.value.last_status == "succeeded"
    opener.open.assert_called_once()


@pytest.mark.parametrize("status", ["failed", "canceled"])
def test_terminal_run_failure_does_not_download(setup_client, status):
    client, opener, _ = setup_client
    opener.open.return_value = run_response(status, errorCode="AGENT_ERROR")
    with pytest.raises(RunTerminated) as failure:
        client.wait_for_prototype(RUN_ID)
    assert failure.value.status == status
    assert failure.value.error_code == "AGENT_ERROR"
    assert failure.value.run_id == RUN_ID
    opener.open.assert_called_once()


@pytest.mark.parametrize("fields", [
    {"deliverableValid": False}, {"deliverableValid": "true"}, {"deliverableEntryFile": None},
    {"deliverableEntryFile": "../index.html"}, {"deliverableEntryFile": "folder/../index.html"},
    {"deliverableEntryFile": "https://other.test/index.html"}, {"deliverableEntryFile": "file.pdf"},
    {"deliverableEntryFile": r"folder\index.html"}, {"deliverableEntryFile": "path/%2e%2e/x.html"},
])
def test_rejects_unvalidated_or_unsafe_deliverable(setup_client, fields):
    client, opener, _ = setup_client
    opener.open.return_value = run_response(**fields)
    with pytest.raises(InvalidPrototype):
        client.wait_for_prototype(RUN_ID)
    opener.open.assert_called_once()


@pytest.mark.parametrize("body,content_type", [
    (b"", "text/html"),
    (b"<html><body>  </body></html>", "text/html"),
    (b"<html><body>\xff</body></html>", "text/html"),
    (b"<html><body>prototype</body></html>", "application/json"),
    (b"x" * (8 * 1024 * 1024 + 1), "text/html"),
], ids=["empty", "empty-body", "non-utf8", "bad-mime", "too-large"])
def test_rejects_invalid_or_oversized_download(setup_client, body, content_type):
    client, opener, _ = setup_client
    opener.open.side_effect = [run_response(), Response(200, body, content_type)]
    with pytest.raises(InvalidPrototype):
        client.wait_for_prototype(RUN_ID)
    assert opener.open.call_count == 2


def test_missing_download_becomes_invalid_prototype(setup_client):
    client, opener, _ = setup_client
    opener.open.side_effect = [run_response(), api_error(404, "FILE_NOT_FOUND")]
    with pytest.raises(InvalidPrototype, match="could not be found"):
        client.wait_for_prototype(RUN_ID)


@pytest.mark.parametrize("fields", [
    {"id": "different"}, {"projectId": "different"}, {"status": "new-server-state"},
])
def test_rejects_unexpected_status_payload(setup_client, fields):
    client, opener, _ = setup_client
    opener.open.return_value = run_response(**fields)
    with pytest.raises(ProtocolError):
        client.get_run(RUN_ID)


def test_non_json_http_200_is_a_protocol_error(setup_client):
    client, opener, _ = setup_client
    opener.open.return_value = Response(200, b"<html>proxy page</html>", "text/html")
    with pytest.raises(ProtocolError, match="JSON"):
        client.get_run(RUN_ID)


def test_status_404_is_not_retried(setup_client):
    client, opener, _ = setup_client
    opener.open.side_effect = api_error(404, "NOT_FOUND")
    with pytest.raises(APIError) as failure:
        client.wait_for_prototype(RUN_ID)
    assert failure.value.status_code == 404
    assert failure.value.run_id == RUN_ID
    opener.open.assert_called_once()

