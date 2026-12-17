from datetime import datetime

import pytest
from playwright.sync_api import expect


@pytest.mark.parametrize("width", [1280, 390])
def test_unlink_task_from_goal_and_link_another_without_deleting(browser, server, width):
    now = datetime.fromisoformat("2026-11-20T12:00:00+01:00")
    with browser.new_page(viewport={"width": width, "height": 850}, java_script_enabled=width == 1280) as page:
        if width == 1280:
            page.clock.set_fixed_time(now)
        with server(now) as (base, _):
            page.goto(base + "/tareas/nueva")
            page.get_by_label("Título de la tarea").fill("Preparar revisión")
            page.get_by_label("Fecha de vencimiento").fill("2026-11-25")
            page.get_by_role("button", name="Revisar tarea", exact=True).click()
            page.get_by_role("button", name="Confirmar tarea", exact=True).click()
            task = page.url.removeprefix(base)
            goals = []
            for title in ("Objetivo inicial", "Objetivo correcto"):
                page.goto(base + "/objetivos")
                page.get_by_text("Nuevo objetivo", exact=True).click()
                page.get_by_label("Título del objetivo").fill(title)
                page.get_by_role("button", name="Crear objetivo", exact=True).click()
                goals.append(page.url.removeprefix(base))
            page.goto(base + goals[0])
            page.get_by_text("Vincular tarea", exact=True).click()
            page.get_by_label("Tarea", exact=True).select_option(label="Preparar revisión")
            page.get_by_role("button", name="Guardar vínculo", exact=True).click()
            page.get_by_role("link", name="Preparar revisión", exact=True).click()
            expect(page.get_by_role("link", name="Objetivo inicial", exact=True)).to_be_visible()
            page.get_by_role("link", name="Objetivo inicial", exact=True).click()
            page.get_by_role("button", name="Quitar vínculo con Preparar revisión", exact=True).click()
            expect(page.get_by_text("Sin tareas vinculadas.", exact=True)).to_be_visible()
            expect(page.get_by_role("link", name="Preparar revisión", exact=True)).to_have_count(0)
            page.goto(base + task)
            expect(page.get_by_role("heading", name="Preparar revisión", exact=True)).to_be_visible()
            expect(page.get_by_role("link", name="Objetivo inicial", exact=True)).to_have_count(0)
            page.goto(base + goals[1])
            page.get_by_text("Vincular tarea", exact=True).click()
            page.get_by_label("Tarea", exact=True).select_option(label="Preparar revisión")
            page.get_by_role("button", name="Guardar vínculo", exact=True).click()
            expect(page.get_by_role("link", name="Preparar revisión", exact=True)).to_be_visible()
            assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
        with server(now) as (base, _):
            page.goto(base + task)
            expect(page.get_by_role("link", name="Objetivo correcto", exact=True)).to_be_visible()
            page.goto(base + goals[0])
            expect(page.get_by_text("Sin tareas vinculadas.", exact=True)).to_be_visible()


def test_manual_goal_state_and_dated_metric_evaluation(browser, server):
    with server(datetime.fromisoformat("2026-11-20T12:00:00+01:00")) as (base, set_clock), browser.new_page() as page:
        page.goto(base)
        page.get_by_role("link", name="Objetivos").click()
        page.get_by_text("Nuevo objetivo", exact=True).click()
        page.get_by_label("Título del objetivo").fill("Mejorar fiabilidad")
        page.get_by_label("Estado", exact=True).select_option("En riesgo")
        page.get_by_label("Fecha de evaluación").fill("2026-11-20")
        page.get_by_role("button", name="Crear objetivo").click()
        page.get_by_text("Añadir métrica", exact=True).click()
        page.get_by_label("Título de la métrica").fill("Fallos")
        page.get_by_label("Condición", exact=True).select_option("le")
        page.get_by_label("Valor objetivo").fill("5")
        page.get_by_role("button", name="Guardar métrica").click()
        expect(page.get_by_text("Evaluación al 2026-11-20")).to_contain_text("Sin evaluar")

        def measure(value):
            metric = page.locator("article").filter(has=page.get_by_role("heading", name="Fallos"))
            metric.get_by_text("Registrar medición", exact=True).click()
            metric.get_by_label("Valor medido").fill(value)
            metric.get_by_role("button", name="Guardar medición").click()

        measure("4,5")
        set_clock(datetime.fromisoformat("2026-11-21T12:00:00+01:00"))
        measure("8")
        expect(page.get_by_text("Evaluación al 2026-11-20")).to_contain_text("Cumple la meta")
        expect(page.get_by_text("Valor actual · 8")).to_be_visible()
        expect(page.locator(".task-heading .status")).to_have_text("En riesgo")
        page.get_by_text("Cambiar estado o fecha de evaluación", exact=True).click()
        page.get_by_label("Fecha de evaluación").fill("2026-11-21")
        page.get_by_role("button", name="Guardar cambios").click()
        expect(page.get_by_text("Evaluación al 2026-11-21")).to_contain_text("Fuera de meta")
        page.get_by_text("Añadir métrica", exact=True).click()
        page.get_by_label("Título de la métrica").fill("Revisión con PSW")
        page.get_by_label("Tipo de valor").select_option("boolean")
        page.get_by_label("Valor esperado").select_option("No")
        page.get_by_role("button", name="Guardar métrica").click()
        metric = page.locator("article").filter(has=page.get_by_role("heading", name="Revisión con PSW"))
        metric.get_by_text("Registrar medición", exact=True).click()
        metric.get_by_label("Valor medido").select_option("No")
        metric.get_by_role("button", name="Guardar medición").click()
        expect(metric.get_by_text("Evaluación al 2026-11-21")).to_contain_text("Cumple la meta")
