from pos.central.extensions import db


DASHBOARD_URL = "/api/v1/dashboard/summary"


def test_dashboard_summary_empty_database(client):
    response = client.get(DASHBOARD_URL)

    assert response.status_code == 200
    assert response.is_json

    data = response.json

    assert data["total_transactions"] == 0
    assert data["total_transaction_lines"] == 0
    assert data["total_tenders"] == 0
    assert data["total_approvals"] == 0


def test_dashboard_summary_returns_all_expected_fields(client):
    response = client.get(DASHBOARD_URL)

    assert response.status_code == 200

    expected_fields = {
        "total_transactions",
        "total_transaction_lines",
        "total_tenders",
        "total_approvals"
    }

    assert set(response.json.keys()) == expected_fields


def test_dashboard_summary_values_are_non_negative(client):
    response = client.get(DASHBOARD_URL)

    assert response.status_code == 200

    for value in response.json.values():
        assert isinstance(value, int)
        assert value >= 0


def test_dashboard_summary_database_error(app, client, monkeypatch):
    def raise_database_error(*args, **kwargs):
        raise Exception("Test database error")

    with app.app_context():
        monkeypatch.setattr(
            db.session,
            "query",
            raise_database_error
        )

        response = client.get(DASHBOARD_URL)

    assert response.status_code == 500
    assert response.json["error"] == "Unable to load dashboard summary"
    assert response.json["details"] == "Test database error"

