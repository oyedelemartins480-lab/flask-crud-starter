import re
from app import create_app


def test_crud(tmp_path):
    client = create_app(tmp_path / "t.db").test_client()
    token = re.search('name=token value="(\\w+)"', client.get("/").text).group(1)
    assert client.post("/save", data={"body": "x"}).status_code == 400
    client.post("/save", data={"body": "first", "token": token})
    client.post("/save", data={"body": "second", "id": "1", "token": token})
    assert "second" in client.get("/").text
    client.post("/delete/1", data={"token": token})
    assert "second" not in client.get("/").text
