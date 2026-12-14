from datetime import timedelta

import pytest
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
        page.get_by_role("link", name="Volver a Recordatorios", exact=True).click()
        expect(page).to_have_url(base + "/recordatorios")
        page.goto(base)
        expect(page.locator("main")).not_to_contain_text("Revisar el pedido")
        page.goto(base + "/configuracion")
        page.get_by_role("link", name="Historial de eliminaciones").click()
        expect(page.locator("main")).to_contain_text("Pedido duplicado")
        expect(page.locator("main")).to_contain_text("Revisar el pedido")
        expect(page.locator("[data-deletion-return]")).to_have_count(0)


@pytest.mark.parametrize("width", [1440, 390])
def test_delete_checklist_item_then_return_to_task(browser, server, instant, width):
    now = instant[0]
    with server(now) as (base, _), browser.new_page(
            viewport={"width": width, "height": 900}, timezone_id="Europe/Madrid") as page:
        page.clock.set_fixed_time(now)
        page.goto(base + "/tareas/nueva")
        page.get_by_label("Título de la tarea").fill("Preparar revisión")
        page.get_by_label("Fecha de vencimiento").fill(now.date().isoformat())
        page.get_by_role("button", name="Añadir elemento", exact=True).click()
        row = page.locator("fieldset").last
        row.get_by_label("Título del elemento").fill("Adjunto duplicado")
        row.get_by_label("Fecha prevista").fill(now.date().isoformat())
        page.get_by_role("button", name="Revisar tarea").click()
        page.get_by_role("button", name="Confirmar tarea").click()
        detail = page.url
        page.locator("[data-item]").get_by_role("link", name="Eliminar elemento", exact=True).click()
        page.get_by_role("button", name="Confirmar eliminación").click()
        expect(page.get_by_role("heading", name="Historial de eliminaciones", exact=True)).to_be_visible()
        expect(page.locator("main")).to_contain_text("Adjunto duplicado")
        page.reload()
        back = page.get_by_role("link", name="Volver a la tarea", exact=True)
        expect(back).to_be_visible()
        back.click()
        expect(page).to_have_url(detail)
        expect(page.get_by_role("heading", name="Preparar revisión", exact=True)).to_be_visible()
        expect(page.locator("[data-item]")).to_have_count(0)
        assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
