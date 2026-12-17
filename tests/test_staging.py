import re
from datetime import datetime
from uuid import uuid4


def test_staging_acceptance(client, draft, instant):
    def day(number):
        instant[0] = datetime.fromisoformat(f"2026-11-{number:02}T12:00:00+01:00")

    day(17)
    data = draft(title="Preparar staging", due="2026-11-24",
                 item_title=["VPN", "Certificado"], item_planned=["2026-11-19", "2026-11-23"])
    path = client.post("/tareas", data=data).location
    vpn, cert = re.findall('data-item="([^"]+)"', client.get(path).text)
    blocker = client.post("/tareas", data=draft(title="Requisito externo C", due="2026-11-30",
                          item_title=[], item_description=[], item_planned=[])).location
    form = {"csrf": data["csrf"]}

    def post(suffix, **fields):
        return client.post(path + suffix, data=form | fields)

    def reminder(item, date, title):
        key = uuid4().hex
        assert post("/recordatorios", key=key, item_id=item, day=date, text=title).status_code == 303
        return key

    reminder(vpn, "2026-11-18", "Preguntar por la VPN")
    first = reminder(cert, "2026-11-20", "Preguntar por la emisión")
    second = reminder(cert, "2026-11-22", "Confirmar la entrega")
    assert post("/vinculos/task", prerequisite=blocker.split("/")[-1]).status_code == 303

    day(18)
    assert post(f"/elementos/{vpn}/completar").status_code == 303
    assert "Preguntar por la VPN" not in client.get("/").text
    day(21)
    assert "Recordatorio pendiente · Preguntar por la emisión" in client.get("/").text
    assert post(f"/recordatorios/{first}/atender", note="La emisión del certificado está bloqueada").status_code == 303
    assert post("/organizacion", state="En espera", priority="Importante").status_code == 303
    day(22)
    assert "Confirmar la entrega" in client.get("/").text
    day(23)
    assert post(f"/recordatorios/{second}/atender").status_code == 303
    assert "Previsto hoy · Certificado" in client.get("/").text
    day(24)
    for grouping in ("prioridad", "vencimiento", "estado"):
        html = client.get("/?agrupar=" + grouping).text
        assert html.count('data-task="' + path.split("/")[-1] + '"') == 1
        assert "Vence hoy" in html and "Previsión superada · Certificado" in html
        assert "Bloquea · Preparar staging" in html
    assert post("/finalizar").status_code == 409
    day(25)
    assert "Compromiso vencido" in client.get("/").text
    assert post("/elementos", key=uuid4().hex, title="Validar HTTPS", planned="2026-11-28").status_code == 303
    day(26)
    review = post("/compromiso/revisar", previous_due="2026-11-24", due="2026-11-27")
    assert review.status_code == 200 and "Validar HTTPS · 2026-11-28 → 2026-11-27" in review.text
    assert 'name="due" value="2026-11-24"' in client.get(path).text
    review = post("/compromiso/revisar", previous_due="2026-11-24", due="2026-11-28")
    assert review.status_code == 200 and "No es necesario cambiar ninguna previsión" in review.text
    plan = re.search('name="plan" value="([^"]+)"', review.text)[1]
    assert post("/compromiso", plan=plan).status_code == 303
    html = client.get("/").text
    assert "Compromiso vencido" not in html and "Previsión superada · Certificado" in html
    day(28)
    https = re.findall('data-item="([^"]+)"', client.get(path).text)[-1]
    for item in (cert, https):
        assert post(f"/elementos/{item}/completar").status_code == 303
    blocked = post("/finalizar")
    assert blocked.status_code == 409 and "Requisito externo C" in blocked.text
    assert client.post(blocker + "/finalizar", data=form).status_code == 303
    assert post("/finalizar").status_code == 303
    assert path not in client.get("/").text and path in client.get("/tareas").text
    detail = client.get(path + "?vista=notas").text
    assert "El compromiso anterior ya estaba vencido" in client.get(path + "?vista=historial").text
    assert "La emisión del certificado está bloqueada" in detail
