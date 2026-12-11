from datetime import datetime

import pytest
from playwright.sync_api import expect


@pytest.mark.parametrize("width", [1280, 390])
def test_visual_color_wheel_and_remove_color(browser, server, width):
    with server(datetime.fromisoformat("2026-11-20T12:00:00+01:00")) as (base, _), browser.new_page() as page:
        page.set_viewport_size({"width": width, "height": 800})
        page.goto(base)
        settings = page.get_by_role("navigation").get_by_role("link", name="Configuración", exact=True)
        settings.click()
        page.get_by_role("link", name="Gestionar etiquetas", exact=True).click()
        expect(settings).to_have_attribute("aria-current", "location")
        expect(page.get_by_role("heading", name="Etiquetas", exact=True)).to_be_visible()
        page.get_by_text("Nueva etiqueta", exact=True).click()
        page.get_by_label("Nombre", exact=True).fill("Herramientas")
        wheel = page.locator(".tag-wheel")
        expect(wheel).to_be_visible()
        wheel.click(position={"x": 64, "y": 2})
        expect(page.get_by_label("Sin color")).not_to_be_checked()
        value = page.get_by_label("Color exacto").input_value()
        assert value != "#127570"
        page.get_by_role("button", name="Crear etiqueta").click()
        tag = page.locator("details").filter(has_text="Herramientas")
        expect(tag.locator(".tag-chip")).to_have_attribute("style", f"background-color:{value};color:#000")
        tag.get_by_text("Herramientas").click()
        tag.get_by_label("Sin color").check()
        tag.get_by_role("button", name="Guardar etiqueta").click()
        assert tag.locator(".tag-chip").get_attribute("style") is None
        assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
        page.get_by_role("main").get_by_role("link", name="Configuración", exact=False).click()
        expect(page.get_by_role("heading", name="Versión y actualizaciones", exact=True)).to_be_visible()
