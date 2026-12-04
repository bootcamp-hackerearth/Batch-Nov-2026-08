import pytest

from pos.decorators import retry, timed


def test_timed_keeps_result_and_name(capsys):
    @timed
    def add(a, b):
        """Add two numbers."""
        return a + b

    assert add(1, 2) == 3
    assert add.__name__ == "add"                    # functools.wraps
    assert add.__doc__ == "Add two numbers."
    assert "add took" in capsys.readouterr().out


def test_retry_succeeds_after_failures():
    calls = []

    @retry(3)
    def flaky():
        calls.append(1)
        if len(calls) < 3:
            raise ConnectionError("network down")
        return "ok"

    assert flaky() == "ok"
    assert len(calls) == 3


def test_retry_gives_up_after_max_attempts():
    calls = []

    @retry(3)
    def always_fails():
        calls.append(1)
        raise ConnectionError("network down")

    with pytest.raises(ConnectionError):
        always_fails()
    assert len(calls) == 3


def test_retry_does_not_repeat_a_success():
    calls = []

    @retry(3)
    def works():
        calls.append(1)
        return "fine"

    assert works() == "fine"
    assert len(calls) == 1