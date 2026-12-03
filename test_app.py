from app import app


def client():
    app.config["TESTING"] = True
    return app.test_client()


def test_home():
    res = client().get("/")
    assert res.status_code == 200
    assert "message" in res.get_json()


def test_health():
    res = client().get("/health")
    assert res.get_json() == {"status": "ok"}


def test_add():
    res = client().get("/add/2/3")
    assert res.get_json()["result"] == 5
