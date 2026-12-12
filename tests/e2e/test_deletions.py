from datetime import timedelta

from playwright.sync_api import expect


def test_cancel_then_delete_reminder(browser, server, instant):
    now = instant[0]
    with server(now) as (base, set_clock), browser.new_page() as page:
        page.goto(base + "/recordatorios/nuevo")
        page.get_by_label("Qué quieres recordar").fill("Revisar el pedido")
        page.get_by_label("Recordarme el").fill(now.date().isoformat())
        page.get_by_role("button", name="Guardar recordatorio").click()
        detail = page.url
        page.get_by_role("link", name="Eliminar recordatorio").click()
        page.get_by_role("link", name="Cancelar").click()
        expect(page).to_have_url(detail)
        page.get_by_role("link", name="Eliminar recordatorio").click()
        page.get_by_label("Motivo de la eliminación").fill("Pedido duplicado")
        set_clock(now + timedelta(minutes=5))
        page.get_by_role("button", name="Confirmar eliminación").click()
        expect(page.locator("time")).to_have_text("2026-11-20 00:15:00")
        page.goto(base)
        expect(page.locator("main")).not_to_contain_text("Revisar el pedido")
        page.goto(base + "/configuracion")
        page.get_by_role("link", name="Historial de eliminaciones").click()
        expect(page.locator("main")).to_contain_text("Pedido duplicado")
        expect(page.locator("main")).to_contain_text("Revisar el pedido")
