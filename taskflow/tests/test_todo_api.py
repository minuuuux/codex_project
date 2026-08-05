from fastapi import HTTPException
import pytest

import todo_api


@pytest.fixture(autouse=True)
def isolated_database(tmp_path):
    # 테스트마다 새 SQLite 파일을 사용해 서로 영향을 주지 않게 한다.
    todo_api.configure_database(tmp_path / "test_taskflow.sqlite3")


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
