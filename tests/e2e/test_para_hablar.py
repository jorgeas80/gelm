from datetime import datetime

import pytest
from playwright.sync_api import expect


@pytest.mark.parametrize("width", [1280, 390])
def test_reference_people_at_creation_detail_and_restart(browser, server, width):
    now = datetime.fromisoformat("2026-11-20T12:00:00+01:00")
    with browser.new_page(viewport={"width": width, "height": 850}, java_script_enabled=width == 1280) as page:
        if width == 1280:
            page.clock.set_fixed_time(now)
        with server(now) as (base, _):
            persons = []
            for name in ("Ana", "Luis", "Equipo C"):
                page.goto(base + "/para-hablar")
                page.get_by_label("Nombre o acrónimo").fill(name)
                page.get_by_role("button", name="Añadir persona", exact=True).click()
                persons.append(page.url.removeprefix(base))
            page.goto(base + "/tareas/nueva")
            page.get_by_label("Título de la tarea").fill("Preparar propuesta")
            page.get_by_label("Fecha de vencimiento").fill("2026-11-25")
            selection = page.get_by_role("group", name="Personas de referencia", exact=False)
            for name in ("Ana", "Luis"):
                selection.get_by_role("checkbox", name=name, exact=True).check()
            page.get_by_role("button", name="Revisar tarea", exact=True).click()
            expect(page.get_by_role("listitem").filter(has_text="Ana")).to_be_visible()
            page.get_by_role("button", name="Volver a editar", exact=True).click()
            expect(selection.get_by_role("checkbox", name="Luis", exact=True)).to_be_checked()
            page.get_by_role("button", name="Revisar tarea", exact=True).click()
            page.get_by_role("button", name="Confirmar tarea", exact=True).click()
            task = page.url.removeprefix(base)
            page.goto(base + "/seguimiento/nuevo")
            page.get_by_label("Título del seguimiento").fill("Esperar aprobación")
            for name in ("Ana", "Luis"):
                selection.get_by_role("checkbox", name=name, exact=True).check()
            page.get_by_role("button", name="Guardar seguimiento", exact=True).click()
            followup = page.url.removeprefix(base)
            for path in (task, followup):
                page.goto(base + path)
                page.locator(".task-tabs").get_by_role("link", name="Personas", exact=True).click()
                links = page.get_by_role("region", name="Personas de referencia", exact=True)
                expect(links.get_by_role("link", name="Ana", exact=True)).to_be_visible()
                links.get_by_role("button", name="Quitar referencia a Luis", exact=True).click()
                expect(links.get_by_role("link", name="Luis", exact=True)).to_have_count(0)
                links.get_by_text("Añadir personas de referencia", exact=True).click()
                links.get_by_role("checkbox", name="Equipo C", exact=True).check()
                links.get_by_role("button", name="Vincular personas seleccionadas", exact=True).click()
                expect(links.get_by_role("link", name="Equipo C", exact=True)).to_be_visible()
                assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
            page.locator(".task-tabs").get_by_role("link", name="Detalle", exact=True).click()
            page.get_by_role("button", name="Cerrar seguimiento", exact=True).click()
            page.goto(base + persons[0])
            expect(page.get_by_role("heading", name="Tareas de referencia", exact=True)).to_have_count(0)
            expect(page.get_by_role("heading", name="Seguimientos de referencia", exact=True)).to_have_count(0)
            expect(page.get_by_text("Sin asuntos pendientes.", exact=True)).to_be_visible()
            page.goto(base + "/para-hablar")
            expect(page.get_by_text("0 asuntos pendientes", exact=True)).to_have_count(3)
        with server(now) as (base, _):
            for path in (task, followup):
                page.goto(base + path)
                page.locator(".task-tabs").get_by_role("link", name="Personas", exact=True).click()
                links = page.get_by_role("region", name="Personas de referencia", exact=True)
                expect(links.get_by_role("link", name="Ana", exact=True)).to_have_attribute("href", persons[0])
                expect(links.get_by_role("link", name="Equipo C", exact=True)).to_have_attribute("href", persons[2])
                expect(links.get_by_role("link", name="Luis", exact=True)).to_have_count(0)


@pytest.mark.parametrize("width", [1280, 390])
def test_keep_topic_until_resolved(browser, server, width):
    with server(datetime.fromisoformat("2026-11-20T12:00:00+01:00")) as (base, _), browser.new_page(
            java_script_enabled=width == 1280) as page:
        page.goto(base)
        page.set_viewport_size({"width": width, "height": 850})
        page.get_by_role("link", name="Personas", exact=True).click()
        page.get_by_label("Nombre o acrónimo").fill("Ana")
        page.get_by_role("button", name="Añadir persona").click()
        expect(page.get_by_role("heading", name="Ana", exact=True)).to_be_visible()
        person = page.url
        labels = page.locator(".entity-tags")
        labels.get_by_text("Etiquetas", exact=True).click()
        labels.get_by_label("Buscar o crear etiqueta", exact=True).fill("Equipo")
        labels.get_by_role("button", name="Añadir etiqueta", exact=True).click()
        page.goto(base + "/para-hablar")
        card = page.get_by_role("article").filter(has=page.get_by_role("link", name="Ana", exact=True))
        expect(card.locator(".tag-chip")).to_have_text("Equipo")
        expect(card.get_by_text("0 asuntos pendientes", exact=True)).to_be_visible()
        assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
        page.goto(person)
        page.get_by_label("Qué quieres hablar").fill("Preguntar cuándo estará el certificado")
        page.get_by_role("button", name="Apuntar tema").click()
        page.reload()
        expect(page.get_by_text("Preguntar cuándo estará el certificado")).to_be_visible()
        expect(page.locator("[data-conversation-reminder]")).to_contain_text("Sin fecha")
        page.goto(base)
        expect(page.locator("[data-standalone-reminder]")).to_have_count(0)
        page.goto(person)
        page.get_by_role("link", name="Cambiar tema o fecha", exact=True).click()
        page.get_by_label("Recordarme el", exact=False).fill("2026-11-21")
        page.get_by_role("button", name="Guardar cambios", exact=True).click()
        assert page.url == person
        expect(page.locator("[data-conversation-reminder]")).to_contain_text("2026-11-21")
        page.get_by_role("link", name="Cambiar tema o fecha", exact=True).click()
        page.get_by_label("Recordarme el", exact=False).fill("")
        page.get_by_role("button", name="Guardar cambios", exact=True).click()
        expect(page.locator("[data-conversation-reminder]")).to_contain_text("Sin fecha")
        page.get_by_text("Atender recordatorio", exact=True).click()
        page.get_by_role("button", name="Marcar como atendido", exact=True).click()
        expect(page.get_by_text("Sin asuntos pendientes.")).to_be_visible()
        page.get_by_text("Historial (1)").click()
        expect(page.get_by_text("Preguntar cuándo estará el certificado")).to_be_visible()
        assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")


@pytest.mark.parametrize("width", [1280, 390])
def test_dated_topic_becomes_focus_notice_and_keeps_shared_resolution(browser, server, width):
    with server(datetime.fromisoformat("2026-11-20T12:00:00+01:00")) as (base, set_clock), browser.new_page(
            viewport={"width": width, "height": 850}, java_script_enabled=width == 1280) as page:
        page.goto(base + "/personas")
        page.get_by_label("Nombre o acrónimo").fill("Ana")
        page.get_by_role("button", name="Añadir persona", exact=True).click()
        person = page.url
        page.get_by_label("Qué quieres hablar").fill("Consultar la propuesta")
        page.get_by_label("Recordarme el", exact=False).fill("2026-11-21")
        page.get_by_role("button", name="Apuntar tema", exact=True).click()
        expect(page.locator("[data-conversation-reminder]")).to_contain_text("2026-11-21")
        page.goto(base)
        expect(page.locator("[data-standalone-reminder]")).to_have_count(0)
        set_clock(datetime.fromisoformat("2026-11-21T12:00:00+01:00"))
        page.reload()
        card = page.locator("[data-standalone-reminder]")
        expect(card).to_contain_text("Consultar la propuesta")
        card.get_by_text("Atender recordatorio", exact=True).click()
        card.get_by_label("Nota", exact=False).first.fill("Acordado con Ana")
        card.get_by_role("button", name="Marcar como atendido", exact=True).click()
        expect(page.get_by_text("Acordado con Ana", exact=True)).to_be_visible()
        page.goto(person)
        expect(page.locator("[data-conversation-reminder]")).to_have_count(0)
        page.get_by_text("Historial (1)", exact=True).click()
        expect(page.get_by_text("Acordado con Ana", exact=True)).to_be_visible()
