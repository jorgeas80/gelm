from datetime import datetime

from playwright.sync_api import expect


def test_visual_color_wheel_and_remove_color(browser, server):
    with server(datetime.fromisoformat("2026-11-20T12:00:00+01:00")) as (base, _), browser.new_page() as page:
        page.goto(base + "/gestion/etiquetas")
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
