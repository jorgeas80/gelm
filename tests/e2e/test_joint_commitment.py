from datetime import datetime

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
            page.get_by_text("Renegociar compromiso", exact=True).click()
            page.get_by_label("Nueva fecha de compromiso").fill("2026-11-20")
            page.get_by_role("button", name="Revisar nuevo compromiso").click()
            expect(page.get_by_role("heading", name="Previsiones que se adelantarán")).to_be_visible()
            expect(page.get_by_text("Preparar · 2026-11-21 → 2026-11-20")).to_be_visible()
            expect(page.get_by_text("Revisar · 2026-11-21 → 2026-11-20")).to_be_visible()
            page.get_by_role("link", name="Cancelar", exact=True).click()
            expect(page.locator(".facts")).to_contain_text("Vencimiento · 2026-11-21")
            page.get_by_text("Renegociar compromiso", exact=True).click()
            page.get_by_label("Nueva fecha de compromiso").fill("2026-11-20")
            page.get_by_role("button", name="Revisar nuevo compromiso").click()
            page.get_by_role("button", name="Confirmar compromiso y previsiones").click()
            expect(page.locator(".facts")).to_contain_text("Vencimiento · 2026-11-20")
            for row in page.locator("[data-item]").all():
                expect(row).to_contain_text("Previsión · 2026-11-20")
            page.get_by_role("link", name="Focus Now", exact=True).click()
            card = page.locator("[data-task]")
            expect(card).to_have_count(1)
            for reason in ("Vence hoy", "Previsto hoy · Preparar", "Previsto hoy · Revisar"):
                expect(card).to_contain_text(reason)
        with server(today) as (base, _):
            page.goto(base + path)
            expect(page.locator(".facts")).to_contain_text("Vencimiento · 2026-11-20")
            page.get_by_text("Historial de previsiones", exact=True).click()
            expect(page.get_by_text("Preparar · 2026-11-21 → 2026-11-20")).to_be_visible()
            expect(page.get_by_text("Revisar · 2026-11-21 → 2026-11-20")).to_be_visible()
