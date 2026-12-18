from datetime import datetime

import pytest
from playwright.sync_api import expect


def paste_image(field):
    field.evaluate("""element => {
      const bytes = Uint8Array.from(atob('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVQIHWP4z8DwHwAFgAI/ScLbtAAAAABJRU5ErkJggg=='), c => c.charCodeAt(0));
      const clipboardData = new DataTransfer();
      clipboardData.items.add(new File([bytes], 'image.png', {type: 'image/png'}));
      element.dispatchEvent(new ClipboardEvent('paste', {clipboardData, bubbles: true, cancelable: true}));
    }""")


@pytest.mark.parametrize("width", [1280, 390])
def test_paste_screenshot_review_return_edit_save_download_and_remove(browser, server, width):
    now = datetime.fromisoformat("2026-11-20T12:00:00+01:00")
    with browser.new_page(viewport={"width": width, "height": 850}) as page:
        page.clock.set_fixed_time(now)
        with server(now) as (base, _):
            page.goto(base + "/tareas/nueva")
            page.get_by_label("Título de la tarea").fill("Incidencia con captura")
            description = page.get_by_label("Descripción de la tarea")
            description.fill("Texto que no debe perderse")
            page.get_by_label("Fecha de vencimiento").fill("2026-11-25")
            paste_image(description)
            page.get_by_role("button", name="Revisar tarea", exact=True).click()
            expect(page.get_by_role("heading", name="Revisar tarea", exact=True)).to_be_visible()
            expect(page.get_by_text("captura-", exact=False)).to_be_visible()
            page.get_by_role("button", name="Volver a editar").click()
            expect(description).to_have_value("Texto que no debe perderse")
            expect(page.get_by_role("button", name="Quitar adjunto captura-", exact=False)).to_be_visible()
            page.get_by_label("Archivos adjuntos").set_input_files({
                "name": "documento.txt", "mimeType": "text/plain", "buffer": b"segundo archivo",
            })
            page.get_by_role("button", name="Revisar tarea", exact=True).click()
            page.get_by_role("button", name="Confirmar tarea", exact=True).click()
            task = page.url.removeprefix(base)
            expect(page.get_by_role("link", name="Adjuntos", exact=True)).to_be_visible()
            expect(page.get_by_text("documento.txt", exact=True)).to_have_count(0)
            page.get_by_role("link", name="Adjuntos", exact=True).click()
            expect(page.get_by_role("link", name="documento.txt", exact=True)).to_be_visible()
            screenshot = page.get_by_role("link", name="captura-", exact=False)
            with page.expect_download() as downloaded:
                screenshot.click()
            assert downloaded.value.suggested_filename.endswith(".png")
            assert not downloaded.value.failure()
            assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
            page.get_by_role("link", name="Gestionar adjuntos", exact=True).click()
            card = page.locator("article").filter(has=page.get_by_role("link", name="documento.txt", exact=True))
            card.get_by_role("checkbox").check()
            card.get_by_role("button", name="Eliminar archivo", exact=True).click()
            expect(page.get_by_role("link", name="documento.txt", exact=True)).to_have_count(0)
        with server(now) as (base, _):
            page.goto(base + task + "?vista=adjuntos")
            expect(page.get_by_role("link", name="captura-", exact=False)).to_be_visible()


def test_file_creation_without_javascript_and_followup_note_paste(browser, server):
    now = datetime.fromisoformat("2026-11-20T12:00:00+01:00")
    with server(now) as (base, _):
        with browser.new_page(java_script_enabled=False, viewport={"width": 390, "height": 850}) as page:
            page.goto(base + "/objetivos")
            page.get_by_text("Nuevo objetivo", exact=True).click()
            page.get_by_label("Título del objetivo").fill("Objetivo documentado")
            page.get_by_label("Archivos adjuntos").set_input_files({
                "name": "objetivo.pdf", "mimeType": "application/pdf", "buffer": b"documento local",
            })
            page.get_by_role("button", name="Crear objetivo", exact=True).click()
            expect(page.get_by_role("link", name="objetivo.pdf", exact=True)).to_be_visible()
        with browser.new_page() as page:
            page.clock.set_fixed_time(now)
            page.goto(base + "/seguimiento/nuevo")
            page.get_by_label("Título del seguimiento").fill("Respuesta pendiente")
            page.get_by_role("button", name="Guardar seguimiento", exact=True).click()
            page.get_by_text("Añadir nota", exact=True).click()
            field = page.get_by_label("Nota del seguimiento", exact=True)
            field.fill("Respuesta con evidencia")
            paste_image(field)
            page.get_by_role("button", name="Guardar nota", exact=True).click()
            expect(page.get_by_text("Respuesta con evidencia", exact=True)).to_be_visible()
            expect(page.get_by_role("link", name="captura-", exact=False)).to_be_visible()
            expect(page.get_by_text("Sin revisión programada", exact=True)).to_be_visible()
