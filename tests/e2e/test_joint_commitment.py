from datetime import datetime

import pytest
from playwright.sync_api import expect


def test_advance_commitment_with_checklist_and_restart(browser, server):
    today = datetime.fromisoformat("2026-11-20T12:00:00+01:00")
    with browser.new_context() as context:
        page = context.new_page()
        with server(today) as (base, _):
            page.goto(base + "/tareas/nueva")
            page.get_by_label("Título de la tarea").fill("Entrega para hoy")
            page.get_by_label("Fecha de vencimiento").fill("2026-11-21")
            for title in ("Preparar", "Revisar"):
                page.get_by_role("button", name="Añadir elemento", exact=True).click()
                row = page.locator("fieldset").last
                row.get_by_label("Título del elemento").fill(title)
                row.get_by_label("Fecha prevista").fill("2026-11-21")
            page.get_by_role("button", name="Revisar tarea").click()
            page.get_by_role("button", name="Confirmar tarea").click()
            path = page.url.removeprefix(base)
            page.get_by_label("Nueva fecha de compromiso").fill("2026-11-20")
            page.get_by_role("button", name="Revisar nuevo compromiso").click()
            expect(page.get_by_role("heading", name="Previsiones que se adelantarán")).to_be_visible()
            expect(page.get_by_text("Preparar · 2026-11-21 → 2026-11-20")).to_be_visible()
            expect(page.get_by_text("Revisar · 2026-11-21 → 2026-11-20")).to_be_visible()
            page.get_by_role("link", name="Cancelar", exact=True).click()
            expect(page.get_by_label("Nueva fecha de compromiso")).to_have_value("2026-11-21")
            page.get_by_label("Nueva fecha de compromiso").fill("2026-11-20")
            page.get_by_role("button", name="Revisar nuevo compromiso").click()
            page.get_by_role("button", name="Confirmar compromiso y previsiones").click()
            expect(page.get_by_label("Nueva fecha de compromiso")).to_have_value("2026-11-20")
            for row in page.locator("[data-item]").all():
                expect(row).to_contain_text("Previsión · 2026-11-20")
            page.get_by_role("link", name="Focus Now", exact=True).click()
            card = page.locator("[data-task]")
            expect(card).to_have_count(1)
            for reason in ("Vence hoy", "Previsto hoy · Preparar", "Previsto hoy · Revisar"):
                expect(card).to_contain_text(reason)
        with server(today) as (base, _):
            page.goto(base + path)
            expect(page.get_by_label("Nueva fecha de compromiso")).to_have_value("2026-11-20")
            page.get_by_role("link", name="Historial", exact=True).click()
            page.get_by_text("Historial de previsiones", exact=True).click()
            expect(page.get_by_text("Preparar · 2026-11-21 → 2026-11-20")).to_be_visible()
            expect(page.get_by_text("Revisar · 2026-11-21 → 2026-11-20")).to_be_visible()


@pytest.mark.parametrize("width", [1280, 390])
def test_postpone_commitment_and_choose_individual_dates(browser, server, width):
    today = datetime.fromisoformat("2026-11-20T12:00:00+01:00")
    with browser.new_page(viewport={"width": width, "height": 850}) as page:
        page.clock.set_fixed_time(today)
        with server(today) as (base, _):
            page.goto(base + "/tareas/nueva")
            page.get_by_label("Título de la tarea").fill("Entrega aplazada")
            page.get_by_label("Fecha de vencimiento").fill("2026-11-21")
            for title, day in (("Preparar", "2026-11-20"), ("Revisar", "2026-11-21"),
                               ("Conservar", "2026-11-19")):
                page.get_by_role("button", name="Añadir elemento", exact=True).click()
                row = page.locator("fieldset").last
                row.get_by_label("Título del elemento").fill(title)
                row.get_by_label("Fecha prevista").fill(day)
            page.get_by_role("button", name="Revisar tarea").click()
            page.get_by_role("button", name="Confirmar tarea").click()
            path = page.url.removeprefix(base)
            page.get_by_label("Nueva fecha de compromiso").fill("2026-11-25")
            page.get_by_role("button", name="Revisar nuevo compromiso").click()
            expect(page.get_by_label("Nueva previsión · Preparar", exact=True)).to_have_value("2026-11-20")
            expect(page.get_by_label("Nueva previsión · Conservar", exact=True)).to_have_value("2026-11-19")
            page.get_by_label("Nueva previsión · Preparar", exact=True).fill("2026-11-22")
            page.get_by_role("link", name="Cancelar", exact=True).click()
            expect(page.get_by_label("Nueva fecha de compromiso")).to_have_value("2026-11-21")
            expect(page.locator("[data-item]").filter(
                has=page.get_by_role("heading", name="Preparar", exact=True))).to_contain_text("Previsión · 2026-11-20")
            page.get_by_label("Nueva fecha de compromiso").fill("2026-11-25")
            page.get_by_role("button", name="Revisar nuevo compromiso").click()
            page.get_by_label("Nueva previsión · Preparar", exact=True).fill("2026-11-22")
            page.get_by_label("Nueva previsión · Revisar", exact=True).fill("2026-11-24")
            assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
            page.get_by_role("button", name="Confirmar compromiso y previsiones").click()
            expect(page.get_by_label("Nueva fecha de compromiso")).to_have_value("2026-11-25")
            for title, day in (("Preparar", "2026-11-22"), ("Revisar", "2026-11-24"),
                               ("Conservar", "2026-11-19")):
                expect(page.locator("[data-item]").filter(
                    has=page.get_by_role("heading", name=title, exact=True))).to_contain_text("Previsión · " + day)
        with server(today) as (base, _):
            page.goto(base + path)
            expect(page.get_by_label("Nueva fecha de compromiso")).to_have_value("2026-11-25")
            page.get_by_role("link", name="Historial", exact=True).click()
            page.get_by_text("Historial de previsiones", exact=True).click()
            expect(page.get_by_text("Preparar · 2026-11-20 → 2026-11-22")).to_be_visible()
            expect(page.get_by_text("Revisar · 2026-11-21 → 2026-11-24")).to_be_visible()
