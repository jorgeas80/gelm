from datetime import datetime

import pytest
from playwright.sync_api import expect


@pytest.mark.parametrize("width", [1280, 390])
def test_search_by_note_and_tag_and_clear_filters(browser, server, width):
    with server(datetime.fromisoformat("2026-11-20T12:00:00+01:00")) as (base, _), browser.new_page() as page:
        page.set_viewport_size({"width": width, "height": 800})
        page.goto(base + "/tareas/nueva")
        page.get_by_label("Título de la tarea").fill("Preparar entrega")
        page.get_by_label("Fecha de vencimiento").fill("2026-11-25")
        page.get_by_role("button", name="Revisar tarea").click()
        page.get_by_role("button", name="Confirmar tarea").click()
        path = page.url.removeprefix(base)
        page.locator(".task-tabs").get_by_role("link", name="Notas y recordatorios", exact=True).click()
        page.get_by_text("Añadir nota", exact=True).click()
        page.get_by_label("Texto de la nota").fill("Revisar el certificado https://example.com/manual")
        page.get_by_role("button", name="Guardar nota", exact=True).click()
        page.context.route("https://example.com/manual", lambda route: route.fulfill(body="Manual de prueba"))
        with page.expect_popup() as popup_info:
            page.locator("#notas").get_by_role("link", name="https://example.com/manual", exact=True).click()
        popup = popup_info.value
        expect(popup.locator("body")).to_contain_text("Manual de prueba")
        popup.close()
        tags = page.locator(".entity-tags").first
        tags.get_by_text("Etiquetas", exact=True).click()
        tags.get_by_label("Buscar o crear etiqueta").fill("Equipo")
        tags.get_by_role("button", name="Añadir etiqueta", exact=True).click()
        page.goto(base + "/tareas")
        page.get_by_role("searchbox", name="Buscar tareas", exact=True).fill("CERTIFICADO")
        page.get_by_label("Etiqueta", exact=True).select_option(label="Equipo")
        page.get_by_role("button", name="Buscar", exact=True).click()
        expect(page.get_by_role("status")).to_have_text("1 resultado.")
        expect(page.get_by_role("link", name="Preparar entrega", exact=True)).to_have_attribute("href", path)
        page.reload()
        expect(page.get_by_role("searchbox")).to_have_value("CERTIFICADO")
        page.get_by_role("searchbox").fill("No existe")
        page.get_by_role("button", name="Buscar", exact=True).click()
        expect(page.get_by_role("status")).to_have_text("0 resultados.")
        page.get_by_role("link", name="Limpiar filtros").click()
        expect(page.get_by_role("searchbox")).to_have_value("")
        expect(page.get_by_role("link", name="Preparar entrega", exact=True)).to_be_visible()
        assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
