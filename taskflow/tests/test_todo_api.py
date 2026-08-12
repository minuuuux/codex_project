import asyncio
import json
from urllib.parse import urlencode

from fastapi import HTTPException
import pytest

import todo_api


@pytest.fixture(autouse=True)
def isolated_database(tmp_path):
    # 테스트마다 새 SQLite 파일을 사용해 서로 영향을 주지 않게 한다.
    todo_api.configure_database(tmp_path / "test_taskflow.sqlite3")


async def call_app(method, path, json_body=None, query=None):
    body = json.dumps(json_body).encode() if json_body is not None else b""
    messages = []
    received_request = False
    response_complete = asyncio.Event()

    scope = {
        "type": "http",
        "asgi": {"version": "3.0"},
        "http_version": "1.1",
        "method": method,
        "scheme": "http",
        "path": path,
        "raw_path": path.encode(),
        "query_string": urlencode(query or {}).encode(),
        "headers": [
            (b"host", b"testserver"),
            (b"content-type", b"application/json"),
        ],
        "client": ("testclient", 50000),
        "server": ("testserver", 80),
    }

    async def receive():
        nonlocal received_request
        if received_request:
            await response_complete.wait()
            return {"type": "http.disconnect"}

        received_request = True
        return {"type": "http.request", "body": body, "more_body": False}

    async def send(message):
        messages.append(message)
        if (
            message["type"] == "http.response.body"
            and not message.get("more_body", False)
        ):
            response_complete.set()

    await todo_api.app(scope, receive, send)
    status_code = next(
        message["status"]
        for message in messages
        if message["type"] == "http.response.start"
    )
    response_body = b"".join(
        message.get("body", b"")
        for message in messages
        if message["type"] == "http.response.body"
    )

    return status_code, response_body


def request_app(method, path, json_body=None, query=None):
    return asyncio.run(call_app(method, path, json_body=json_body, query=query))


def test_todo_http_crud_flow():
    create_status, create_body = request_app(
        "POST",
        "/todos",
        json_body={"title": " Ship API route ", "due": "2026-08-07"},
    )

    assert create_status == 201
    created_todo = json.loads(create_body)
    assert created_todo == {
        "id": 1,
        "title": "Ship API route",
        "done": False,
        "due": "2026-08-07",
    }

    list_status, list_body = request_app("GET", "/todos", query={"q": "API"})
    assert list_status == 200
    assert json.loads(list_body) == [created_todo]

    toggle_status, toggle_body = request_app("PATCH", "/todos/1/toggle")
    assert toggle_status == 200
    assert json.loads(toggle_body) == {
        "id": 1,
        "title": "Ship API route",
        "done": True,
        "due": "2026-08-07",
    }

    delete_status, delete_body = request_app("DELETE", "/todos/1")
    assert delete_status == 204
    assert delete_body == b""

    list_status, list_body = request_app("GET", "/todos")
    assert list_status == 200
    assert json.loads(list_body) == []


def test_created_todo_appears_in_list():
    todo = todo_api.create_todo(todo_api.TodoCreate(title="Write API tests"))

    assert todo == todo_api.Todo(
        id=1,
        title="Write API tests",
        done=False,
        due=None,
    )
    assert todo_api.list_todos() == [todo]


def test_todo_persists_after_database_reconnect(tmp_path):
    database_path = tmp_path / "persistent_taskflow.sqlite3"
    todo_api.configure_database(database_path)

    todo = todo_api.create_todo(
        todo_api.TodoCreate(title="Keep after restart", due="2026-08-05")
    )

    assert todo.id == 1

    # 같은 DB 파일을 다시 초기화해 서버 재시작 상황을 흉내 낸다.
    todo_api.configure_database(database_path)
    assert todo_api.list_todos() == [
        todo_api.Todo(
            id=1,
            title="Keep after restart",
            done=False,
            due="2026-08-05",
        )
    ]


def test_list_todos_filters_by_title_keyword():
    api_todo = todo_api.create_todo(todo_api.TodoCreate(title="Write API tests"))
    todo_api.create_todo(todo_api.TodoCreate(title="Review docs"))
    deploy_todo = todo_api.create_todo(todo_api.TodoCreate(title="Deploy API server"))

    assert todo_api.list_todos(q="API") == [api_todo, deploy_todo]


def test_list_todos_with_missing_keyword_returns_empty_list():
    todo_api.create_todo(todo_api.TodoCreate(title="Write API tests"))

    assert todo_api.list_todos(q="missing") == []


def test_list_todos_with_blank_keyword_returns_empty_list():
    todo_api.create_todo(todo_api.TodoCreate(title="Write API tests"))

    assert todo_api.list_todos(q="   ") == []


def test_create_todo_without_title_returns_400():
    with pytest.raises(HTTPException) as error:
        todo_api.create_todo(todo_api.TodoCreate(title="   "))

    assert error.value.status_code == 400
    assert error.value.detail == "Title is required"


def test_toggle_missing_todo_returns_404():
    with pytest.raises(HTTPException) as error:
        todo_api.toggle_todo(999)

    assert error.value.status_code == 404
    assert error.value.detail == "Todo not found"


def test_delete_missing_todo_returns_404():
    with pytest.raises(HTTPException) as error:
        todo_api.delete_todo(999)

    assert error.value.status_code == 404
    assert error.value.detail == "Todo not found"
