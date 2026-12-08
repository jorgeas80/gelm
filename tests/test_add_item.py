from datetime import timedelta
from uuid import uuid4

import pytest


@pytest.mark.parametrize("offset,status", [(-1, 422), (0, 422), (1, 303)])
def test_add_item_after_confirmation(client, draft, instant, offset, status):
    payload = draft()
    path = client.post("/tareas", data=payload).location
    instant[0] += timedelta(days=offset)
    data = dict(csrf=payload["csrf"], key=uuid4().hex, title="Verificar HTTPS",
                description="Comprobar el certificado", planned="2026-11-21")
    assert client.post(path + "/elementos", data=data).status_code == status
    if status == 422:
        assert data["title"] not in client.get(path).text
        data["planned"] = payload["due"]
    for _ in range(2):
        assert client.post(path + "/elementos", data=data).status_code == 303
    detail = client.get(path).text
    assert detail.count(data["title"]) >= 1
    assert detail.count('data-item="') == 3
    assert "Incorporación · " + instant[0].date().isoformat() in detail
    assert client.post(path + "/finalizar", data=data).status_code == 409
