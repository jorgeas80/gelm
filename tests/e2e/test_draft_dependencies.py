from datetime import datetime

from playwright.sync_api import expect


def test_draft_dependency_survives_review_and_blocks_completion(browser, server):
    with server(datetime.fromisoformat("2026-11-20T12:00:00+01:00")) as (base, _), browser.new_page() as page:
        page.goto(base + "/tareas/nueva")
        page.get_by_label("Título de la tarea").fill("Preparar conexión")
        page.get_by_label("Fecha de vencimiento").fill("2026-11-25")
        for title in ("Emitir certificado", "Instalar certificado"):
            page.get_by_role("button", name="Añadir elemento").click()
            row = page.locator("#rows fieldset").last
            row.get_by_label("Título del elemento").fill(title)
            row.get_by_label("Fecha prevista").fill("2026-11-25")
        row.get_by_text("Requisitos del elemento").click()
        row.get_by_role("checkbox", name="Emitir certificado").check()
        page.get_by_role("button", name="Revisar tarea").click()
        expect(page.get_by_text("Requisito · Emitir certificado")).to_be_visible()
        page.get_by_role("button", name="Confirmar tarea").click()
        checklist = page.locator(".checklist")
        expect(checklist.get_by_text("Requisitos pendientes · Emitir certificado")).to_be_visible()
        checklist.get_by_role("button", name="Marcar como completado: Emitir certificado").click()
        expect(checklist.get_by_role("button", name="Marcar como completado: Instalar certificado")).to_be_visible()
