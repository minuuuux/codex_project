from todo import Todo


def test_todo_is_not_done_by_default():
    todo = Todo(title="Write tests")

    assert todo.title == "Write tests"
    assert todo.done is False


def test_todo_can_be_created_as_done():
    todo = Todo(title="Ship small feature", done=True)

    assert todo.done is True
