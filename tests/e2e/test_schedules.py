from datetime import datetime

import pytest
from playwright.sync_api import expect


def at(day):
    return datetime.fromisoformat(day + "T12:00:00+01:00")


@pytest.mark.parametrize("width", [1366, 390])
def test_automatic_tasks_on_weekdays_and_adjustable_quarterly_program(browser, server, width):
    with server(at("2026-11-20")) as (base, set_clock), browser.new_page(viewport={"width": width, "height": 900}) as page:
        page.clock.set_fixed_time(at("2026-11-20"))
        page.goto(base + "/tareas")
        page.get_by_role("navigation").get_by_role("link", name="Tareas automáticas", exact=True).click()
        page.get_by_role("link", name="Nueva programación", exact=True).click()
        page.get_by_label("Título de las tareas").fill("Reservar sitio para la semana siguiente")
        page.get_by_label("Martes", exact=True).check()
        page.get_by_label("Jueves", exact=True).check()
        page.get_by_text("Seleccionar etiquetas", exact=True).click()
        page.get_by_label("Buscar o crear etiqueta", exact=True).fill("Reserva")
        page.get_by_role("button", name="Guardar programación", exact=True).click()
        weekly = page.url
        expect(page.locator("section.card")).to_contain_text("Cada semana · Martes, Jueves")
        expect(page.get_by_label("Próxima aparición")).to_have_value("2026-11-24")
        set_clock(at("2026-11-24"))
        page.clock.set_fixed_time(at("2026-11-24"))
        page.goto(base)
        expect(page.locator("[data-task]")).to_have_count(1)
        page.locator("[data-task]").get_by_role("link", name="Reservar sitio para la semana siguiente").click()
        expect(page.get_by_text("Creada automáticamente para el", exact=False)).to_be_visible()
        expect(page.locator("p.tag-chips .tag-chip")).to_have_text("Reserva")
        set_clock(at("2026-11-26"))
        page.clock.set_fixed_time(at("2026-11-26"))
        page.goto(base)
        expect(page.locator("[data-task]")).to_have_count(2)
        page.goto(weekly)
        expect(page.locator("[data-occurrence]")).to_have_count(2)
        page.get_by_role("button", name="Pausar programación", exact=True).click()
        expect(page.get_by_role("button", name="Reanudar programación", exact=True)).to_be_visible()
        page.goto(base + "/tareas-automaticas/nueva")
        page.get_by_label("Título de las tareas").fill("Revisar features del PI")
        page.get_by_label("Calendario", exact=False).select_option("monthly")
        expect(page.get_by_label("Martes", exact=True)).not_to_be_visible()
        page.get_by_label("Cada cuántos meses", exact=False).fill("3")
        page.get_by_label("Fecha de inicio", exact=True).fill("2026-11-27")
        page.get_by_role("button", name="Guardar programación", exact=True).click()
        monthly = page.url
        page.get_by_label("Próxima aparición", exact=True).fill("2026-11-28")
        page.get_by_role("button", name="Cambiar próxima aparición", exact=True).click()
        set_clock(at("2026-11-27"))
        page.clock.set_fixed_time(at("2026-11-27"))
        page.goto(monthly)
        expect(page.locator("[data-occurrence]")).to_have_count(0)
        set_clock(at("2026-11-28"))
        page.clock.set_fixed_time(at("2026-11-28"))
        page.reload()
        expect(page.locator("[data-occurrence]")).to_have_count(1)
        expect(page.get_by_label("Próxima aparición", exact=True)).to_have_value("2027-02-27")
        page.locator("[data-occurrence]").get_by_role("link", name="Revisar features del PI", exact=True).click()
        expect(page.get_by_label("Nueva fecha de compromiso")).to_have_value("2026-11-28")
        assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
