from datetime import datetime, timedelta

from playwright.sync_api import expect


def test_schedule_postpone_and_attend_in_browser(browser, server, scenarios):
    task = scenarios[0]
    due = datetime.fromisoformat(task["due"] + "T12:00:00+01:00")
    with server(due - timedelta(days=3)) as (base, set_clock), browser.new_page() as page:
        page.goto(base + "/tareas/nueva")
        page.get_by_label("Título de la tarea").fill(task["title"])
        page.get_by_label("Fecha de vencimiento").fill(task["due"])
        page.get_by_role("button", name="Añadir elemento").click()
        item = task["items"][0]
        page.get_by_label("Título del elemento").fill(item["title"])
        page.get_by_label("Fecha prevista").fill(item["planned"])
        page.get_by_role("button", name="Revisar tarea").click()
        page.get_by_role("button", name="Confirmar tarea").click()
        detail = page.url
        page.get_by_text("Programar recordatorio", exact=True).click()
        page.get_by_label("Qué quieres recordar").fill("Consultar disponibilidad")
        page.get_by_label("Recordarme el").fill((due.date() - timedelta(days=2)).isoformat())
        page.get_by_label("Sobre", exact=True).select_option(label=item["title"])
        page.get_by_role("button", name="Guardar recordatorio").click()
        set_clock(due - timedelta(days=1))
        page.goto(base)
        card = page.locator("[data-task]")
        expect(card).to_contain_text("Recordatorio pendiente · Consultar disponibilidad")
        expect(card).to_contain_text(item["title"])
        card.get_by_role("link").click()
        page.get_by_text("Posponer", exact=True).click()
        page.get_by_label("Nueva fecha de aviso").fill(task["due"])
        page.get_by_role("button", name="Guardar nueva fecha").click()
        page.goto(base)
        expect(card).to_have_count(0)
        set_clock(due)
        page.reload()
        expect(card).to_contain_text("Recordatorio para hoy")
        card.get_by_role("link").click()
        page.get_by_text("Atender", exact=True).click()
        page.get_by_label("Nota opcional").fill("Disponible esta tarde")
        page.get_by_role("button", name="Marcar como atendido").click()
        expect(page.locator("#notas")).to_contain_text("Disponible esta tarde")
        page.goto(base)
        expect(card).to_contain_text("Vence hoy")
        expect(card).not_to_contain_text("Consultar disponibilidad")
        page.goto(detail)
        page.get_by_text("Añadir nota", exact=True).click()
        page.get_by_label("Texto de la nota").fill("Verificado")
        page.get_by_role("button", name="Guardar nota").click()
        expect(page.locator("#notas")).to_contain_text("Verificado")
