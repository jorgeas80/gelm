from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

import pytest
from playwright.sync_api import expect

from gelm import runtime


def test_version_and_settings_on_desktop_and_mobile(browser, server):
    build = runtime.current()
    now = datetime.fromisoformat("2026-11-20T12:00:00+01:00")
    with server(now) as (base, _):
        with browser.new_page() as page:
            page.clock.set_fixed_time(now)
            requests = []
            page.on("request", lambda request: requests.append(request.url))
            for width in (1440, 1024, 768, 390, 320):
                page.set_viewport_size({"width": width, "height": 800})
                page.goto(base)
                footer = page.get_by_role("contentinfo", name="Información de GELM")
                expect(footer).to_contain_text(f"GELM v{build.version}")
                expect(footer).to_contain_text(f"Modo · {build.mode}")
                advance = page.get_by_role("link", name="Avanzar un día", exact=True)
                if build.development:
                    expect(advance).to_be_visible()
                    advance.click()
                    expect(page.get_by_text("Vista previa · Solo lectura", exact=True)).to_be_visible()
                    page.get_by_role("link", name="Volver a hoy", exact=True).click()
                else:
                    expect(advance).to_have_count(0)
                navigation = page.get_by_role("navigation", name="Principal")
                navigation.get_by_role("link", name="Configuración", exact=True).click()
                expect(page.get_by_role("heading", name="Configuración", exact=True)).to_be_visible()
                expect(navigation.get_by_role("link", name="Configuración", exact=True)).to_have_attribute("aria-current", "page")
                expect(page.locator("main")).to_contain_text(f"GELM v{build.version}")
                update = page.get_by_role("link", name="Comprobar actualizaciones en GitHub", exact=False)
                expect(update).to_have_attribute("href", "https://github.com/jorgeas80/gelm/releases/latest")
                expect(update).to_have_attribute("target", "_blank")
                assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
            assert requests and all(url.startswith(base + "/") for url in requests)


@pytest.mark.parametrize("index", [0, 1])
def test_lifecycle_across_processes(browser, server, scenarios, index):
    task = scenarios[index]
    due = datetime.fromisoformat(task["due"]).replace(tzinfo=ZoneInfo("Europe/Madrid"))
    before = due - timedelta(seconds=5)
    after = due + timedelta(days=1)
    with browser.new_context(timezone_id="Europe/Madrid") as context:
        page = context.new_page()
        page.clock.install(time=before - timedelta(minutes=1))
        page.clock.pause_at(before)
        with server(before) as (base, set_clock):
            page.goto(base)
            expect(page.get_by_text("Todo al día")).to_be_visible()
            page.get_by_role("link", name="Nueva tarea").click()
            expect(page.get_by_label("Prioridad")).to_have_value("Media")
            page.get_by_label("Título de la tarea").fill(task["title"])
            page.get_by_label("Descripción de la tarea").fill(task["description"])
            page.get_by_label("Prioridad").select_option(task["priority"])
            page.get_by_label("Fecha de vencimiento").fill(task["due"])
            for item in task["items"]:
                page.get_by_role("button", name="Añadir elemento").click()
                row = page.locator("fieldset").last
                row.get_by_label("Título del elemento").fill(item["title"])
                row.get_by_label("Descripción del elemento").fill(item["description"])
                row.get_by_label("Fecha prevista").fill(item["planned"])
            last_date = page.get_by_label("Fecha prevista").last
            last_date.fill(after.date().isoformat())
            page.get_by_role("button", name="Revisar tarea").click()
            expect(page.get_by_role("alert")).to_contain_text("supera el vencimiento")
            last_date.fill(task["due"])
            page.get_by_role("button", name="Revisar tarea").click()
            page.get_by_role("button", name="Volver a editar").click()
            expect(last_date).to_have_value(task["due"])
            expect(page.get_by_label("Descripción de la tarea")).to_have_value(task["description"])
            page.get_by_role("button", name="Revisar tarea").click()
            page.get_by_role("button", name="Confirmar tarea").click()
            path = page.url.removeprefix(base)
            ids = page.locator("[data-item]").evaluate_all("(rows) => rows.map(row => row.dataset.item)")
            page.get_by_role("link", name="Focus Now").click()
            expect(page.get_by_text("Todo al día")).to_be_visible()
            set_clock(due)
            page.clock.fast_forward(5500)
            card = page.locator("[data-task]")
            expect(card).to_have_count(1)
            expect(card.locator("li")).to_have_count(3)
            expect(card).to_contain_text("Vence hoy")
            for item in task["items"]:
                expect(card).to_contain_text("Previsto hoy · " + item["title"])
            set_clock(after)
            page.evaluate("window.dispatchEvent(new Event('focus'))")
            expect(card).to_contain_text("Compromiso vencido")
            card.get_by_role("link").click()
            page.get_by_role("button", name="Finalizar tarea").click()
            expect(page.get_by_role("heading", name="Quedan elementos pendientes")).to_be_visible()
            page.get_by_role("link", name="Volver a la tarea").click()
            for eid in ids:
                page.locator(f'[data-item="{eid}"]').get_by_role("button", name="Marcar como completado").click()
            page.get_by_role("link", name="Mantener abierta").click()
            expect(page.get_by_label("Estado", exact=True)).to_have_value("Pendiente")
            page.get_by_role("button", name="Finalizar tarea").click()
            expect(page.get_by_text("fuera de plazo", exact=False)).to_be_visible()
        with server(after) as (new_base, _):
            page.goto(new_base)
            expect(page.locator("[data-task]")).to_have_count(0)
            page.get_by_role("navigation").get_by_role("link", name="Todas las tareas").click()
            page.get_by_text("Finalizadas (1)").click()
            page.get_by_role("link", name=task["title"]).click()
            assert page.url == new_base + path
            expect(page.locator("main")).to_contain_text("Finalizada · " + after.date().isoformat())
            for eid, item in zip(ids, task["items"], strict=True):
                row = page.locator(f'[data-item="{eid}"]')
                for value in (item["title"], "Previsión · " + item["planned"],
                              "Incorporación · " + before.date().isoformat(),
                              "Completado · " + after.date().isoformat()):
                    expect(row).to_contain_text(value)


def test_midnight_during_initial_render(browser, server):
    today = datetime(2026, 11, 20, tzinfo=ZoneInfo("Europe/Madrid"))
    with server(today - timedelta(seconds=1)) as (base, set_clock):
        with browser.new_context(timezone_id="Europe/Madrid") as context:
            page = context.new_page()
            page.clock.install(time=today)
            def deliver_old_page(route):
                response = route.fetch()
                set_clock(today)
                route.fulfill(response=response)

            page.route(base + "/", deliver_old_page, times=1)
            page.goto(base)
            expect(page.locator("time")).to_have_attribute("datetime", today.date().isoformat())


@pytest.mark.parametrize("width", [1280, 390])
def test_edit_task_content_and_recover_after_restart(browser, server, width):
    today = datetime.fromisoformat("2026-11-20T12:00:00+01:00")
    original = "\nContexto original\n"
    description = "\nDetalles actualizados\nSegunda línea\n"
    with browser.new_context() as context:
        page = context.new_page()
        page.clock.set_fixed_time(today)
        page.set_viewport_size({"width": width, "height": 900})
        with server(today) as (base, _):
            page.goto(base + "/tareas/nueva")
            page.get_by_label("Título de la tarea").fill("Título original")
            page.get_by_label("Descripción de la tarea").fill(original)
            page.get_by_label("Fecha de vencimiento").fill("2026-11-20")
            page.get_by_role("button", name="Revisar tarea").click()
            page.get_by_role("button", name="Confirmar tarea").click()
            path = page.url.removeprefix(base)
            page.get_by_role("link", name="Editar título", exact=True).click()
            page.get_by_label("Título de la tarea").fill("No guardar")
            page.get_by_label("Título de la tarea").press("Escape")
            expect(page.get_by_role("heading", name="Título original", exact=True)).to_be_visible()
            page.get_by_role("link", name="Editar título", exact=True).click()
            page.get_by_label("Título de la tarea").fill("  ")
            page.get_by_role("button", name="Guardar título", exact=True).click()
            expect(page.get_by_role("alert")).to_contain_text("Introduce un título")
            page.get_by_role("link", name="Cancelar", exact=True).click()
            expect(page.get_by_role("alert")).not_to_be_visible()
            page.get_by_role("link", name="Editar título", exact=True).click()
            expect(page.get_by_label("Título de la tarea")).to_have_value("Título original")
            page.get_by_label("Título de la tarea").fill("Informe corregido")
            page.get_by_role("button", name="Guardar título", exact=True).click()
            expect(page.get_by_role("heading", name="Informe corregido", exact=True)).to_be_visible()
            page.get_by_role("link", name="Editar descripción", exact=True).click()
            expect(page.get_by_label("Descripción de la tarea")).to_have_value(original)
            page.get_by_label("Descripción de la tarea").fill(description)
            page.get_by_role("button", name="Guardar descripción", exact=True).click()
            assert page.locator(".task-heading .prose").text_content() == description
            page.get_by_label("Estado", exact=True).select_option("En espera")
            expect(page.get_by_label("Estado", exact=True)).to_have_value("En espera")
            page.get_by_label("Prioridad", exact=True).select_option("Urgente")
            expect(page.get_by_label("Estado", exact=True)).to_have_value("En espera")
            expect(page.get_by_label("Prioridad", exact=True)).to_have_value("Urgente")
            assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
            page.get_by_role("link", name="Focus Now", exact=True).click()
            expect(page.locator("[data-task]")).to_contain_text("Informe corregido")
            page.goto(base + "/tareas")
            expect(page.get_by_role("link", name="Informe corregido", exact=True)).to_be_visible()
        with server(today) as (base, _):
            page.goto(base + path)
            page.get_by_role("link", name="Editar título", exact=True).click()
            expect(page.get_by_label("Título de la tarea")).to_have_value("Informe corregido")
            page.get_by_role("link", name="Cancelar", exact=True).click()
            page.get_by_role("link", name="Editar descripción", exact=True).click()
            expect(page.get_by_label("Descripción de la tarea")).to_have_value(description)
            page.get_by_label("Descripción de la tarea").fill("")
            page.get_by_role("button", name="Guardar descripción", exact=True).click()
            expect(page.locator(".task-heading .prose")).to_have_text("Añadir una descripción")
            page.get_by_role("link", name="Historial", exact=True).click()
            page.get_by_text("Historial de título y descripción", exact=True).click()
            expect(page.get_by_text("Título anterior · Título original", exact=True)).to_be_visible()
            expect(page.get_by_text("Sin descripción", exact=True)).to_be_visible()
            page.get_by_role("link", name="Detalle", exact=True).click()
            page.get_by_role("button", name="Finalizar tarea", exact=True).click()
            expect(page.get_by_role("link", name="Editar título", exact=True)).to_have_count(0)
            expect(page.get_by_role("link", name="Editar descripción", exact=True)).to_have_count(0)
            page.get_by_role("link", name="Historial", exact=True).click()
            expect(page.get_by_text("Historial de título y descripción", exact=True)).to_be_visible()


@pytest.mark.parametrize("width", [1280, 390])
def test_add_checklist_requirements_in_context(browser, server, width):
    with server(datetime.fromisoformat("2026-11-20T12:00:00+01:00")) as (base, _), browser.new_page() as page:
        page.set_viewport_size({"width": width, "height": 900})
        page.goto(base + "/tareas/nueva")
        page.get_by_label("Título de la tarea").fill("Entrega encadenada")
        page.get_by_label("Fecha de vencimiento").fill("2026-11-21")
        page.get_by_role("button", name="Añadir elemento", exact=True).click()
        page.get_by_label("Título del elemento", exact=True).fill("Preparar")
        page.get_by_label("Fecha prevista", exact=True).fill("2026-11-20")
        page.get_by_role("button", name="Revisar tarea").click()
        page.get_by_role("button", name="Confirmar tarea").click()
        page.get_by_text("Añadir elemento de comprobación", exact=True).click()
        page.get_by_label("Título del nuevo elemento").fill("Validar")
        page.get_by_label("Fecha prevista del nuevo elemento").fill("2026-11-21")
        page.get_by_role("checkbox", name="Preparar", exact=True).check()
        page.get_by_role("button", name="Confirmar nuevo elemento").click()
        row = page.locator("[data-item]").filter(has=page.get_by_role("heading", name="Validar", exact=True))
        expect(row).to_contain_text("Requisitos pendientes · Preparar")
        expect(row.get_by_role("button", name="Marcar como completado", exact=False)).to_have_count(0)
        row.get_by_text("Requisitos del elemento (1)", exact=True).click()
        row.get_by_text("Retirar vínculo", exact=True).click()
        row.get_by_label("Motivo", exact=True).fill("Validación independiente")
        row.get_by_role("button", name="Confirmar retirada del vínculo").click()
        expect(row.get_by_role("button", name="Marcar como completado", exact=False)).to_be_visible()
        assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
        page.get_by_role("link", name="Historial", exact=True).click()
        page.get_by_text("Historial de vínculos", exact=True).click()
        expect(page.get_by_text("Validación independiente", exact=True)).to_be_visible()


@pytest.mark.parametrize("width", [1280, 390])
def test_checklist_pending_filter_is_visual_and_resets_on_navigation(browser, server, tmp_path, width):
    now = datetime.fromisoformat("2026-11-20T12:00:00+01:00")
    with server(now) as (base, _), browser.new_page(viewport={"width": width, "height": 900}) as page:
        page.clock.set_fixed_time(now)
        page.goto(base + "/tareas/nueva")
        page.get_by_label("Título de la tarea").fill("Revisar entrega")
        page.get_by_label("Fecha de vencimiento").fill("2026-11-21")
        for title in ("Preparar", "Revisar", "Ya completado", "Ya retirado"):
            page.get_by_role("button", name="Añadir elemento", exact=True).click()
            field = page.locator("#rows fieldset").last
            field.get_by_label("Título del elemento", exact=True).fill(title)
            field.get_by_label("Fecha prevista", exact=True).fill("2026-11-20")
            if title == "Revisar":
                field.get_by_text("Requisitos del elemento", exact=True).click()
                field.get_by_role("checkbox", name="Preparar", exact=True).check()
        page.get_by_role("button", name="Revisar tarea", exact=True).click()
        page.get_by_role("button", name="Confirmar tarea", exact=True).click()
        path = page.url.removeprefix(base)
        rows = page.locator(".checklist [data-item]")
        visible = page.locator(".checklist [data-item]:visible")
        pending = page.get_by_role("checkbox", name="Solo pendientes", exact=True)

        def row(title):
            return rows.filter(has=page.get_by_role("heading", name=title, exact=True))

        row("Ya completado").get_by_role("button", name="Marcar como completado", exact=False).click()
        row("Ya retirado").get_by_text("Retirar elemento", exact=True).click()
        row("Ya retirado").get_by_label("Motivo de retirada").fill("Fuera del alcance")
        row("Ya retirado").get_by_role("button", name="Confirmar retirada", exact=True).click()
        expect(pending).not_to_be_checked()
        expect(visible).to_have_count(4)
        before = (tmp_path / "user" / "gelm.sqlite3").read_bytes()
        pending.check()
        expect(visible).to_have_count(2)
        expect(row("Ya completado")).to_be_hidden()
        expect(row("Ya retirado")).to_be_hidden()
        expect(row("Revisar")).to_contain_text("Requisitos pendientes · Preparar")
        expect(row("Revisar").get_by_role("button", name="Marcar como completado", exact=False)).to_have_count(0)
        expect(page.locator("#lista small")).to_have_text("1/3")
        pending.uncheck()
        expect(visible).to_have_count(4)
        assert (tmp_path / "user" / "gelm.sqlite3").read_bytes() == before
        pending.check()
        page.reload()
        expect(pending).not_to_be_checked()
        expect(visible).to_have_count(4)
        pending.check()
        page.get_by_role("link", name="Invertir orden", exact=True).click()
        expect(pending).not_to_be_checked()
        expect(visible).to_have_count(4)
        pending.check()
        row("Preparar").get_by_role("button", name="Marcar como completado", exact=False).click()
        expect(pending).not_to_be_checked()
        pending.check()
        expect(visible).to_have_count(1)
        row("Revisar").get_by_role("button", name="Marcar como completado", exact=False).click()
        expect(pending).not_to_be_checked()
        pending.check()
        expect(visible).to_have_count(0)
        expect(page.get_by_text("No quedan elementos pendientes.", exact=False)).to_be_visible()
        expect(page.get_by_role("heading", name="Has completado el último elemento", exact=True)).to_be_visible()
        expect(page.locator("#lista small")).to_have_text("3/3")
        pending.uncheck()
        expect(visible).to_have_count(4)
        row("Ya completado").get_by_role("button", name="Desmarcar", exact=True).click()
        pending.check()
        expect(visible).to_have_count(1)
        expect(row("Ya completado")).to_be_visible()
        page.goto(base + "/tareas")
        page.go_back()
        expect(pending).not_to_be_checked()
        expect(visible).to_have_count(4)
        row("Ya completado").get_by_role("button", name="Marcar como completado", exact=False).click()
        page.get_by_role("button", name="Finalizar tarea", exact=True).click()
        expect(pending).not_to_be_checked()
        pending.check()
        expect(visible).to_have_count(0)
        expect(page.get_by_text("No quedan elementos pendientes.", exact=False)).to_be_visible()
        pending.uncheck()
        expect(visible).to_have_count(4)
        assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
        with browser.new_page(java_script_enabled=False) as plain:
            plain.goto(base + path)
            expect(plain.locator(".checklist [data-item]:visible")).to_have_count(4)
            expect(plain.locator("[data-checklist-filter]")).to_be_hidden()
        page.goto(base + "/tareas/nueva")
        page.get_by_label("Título de la tarea").fill("Sin lista")
        page.get_by_label("Fecha de vencimiento").fill("2026-11-21")
        page.get_by_role("button", name="Revisar tarea", exact=True).click()
        page.get_by_role("button", name="Confirmar tarea", exact=True).click()
        expect(pending).to_have_count(0)
        expect(page.get_by_text("Sin elementos de comprobación.", exact=True)).to_be_visible()
