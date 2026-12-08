from datetime import datetime

from playwright.sync_api import expect


def test_keep_topic_until_resolved(browser, server):
    with server(datetime.fromisoformat("2026-11-20T12:00:00+01:00")) as (base, _), browser.new_page() as page:
        page.goto(base)
        page.get_by_role("link", name="Para hablar").click()
        page.get_by_label("Nombre o acrónimo").fill("Ana")
        page.get_by_role("button", name="Añadir persona").click()
        expect(page.get_by_role("heading", name="Para hablar con Ana")).to_be_visible()
        page.get_by_label("Qué quieres hablar").fill("Preguntar cuándo estará el certificado")
        page.get_by_role("button", name="Apuntar asunto").click()
        page.reload()
        expect(page.get_by_text("Preguntar cuándo estará el certificado")).to_be_visible()
        page.get_by_role("button", name="Marcar como resuelto").click()
        expect(page.get_by_text("Sin asuntos pendientes.")).to_be_visible()
        page.get_by_text("Resueltos (1)").click()
        expect(page.get_by_text("Preguntar cuándo estará el certificado")).to_be_visible()
