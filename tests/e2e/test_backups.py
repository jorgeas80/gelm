import re
from datetime import datetime

import pytest
from playwright.sync_api import expect


@pytest.mark.parametrize("width", [1280, 390])
def test_backup_download_restore_custom_destination_and_restart(browser, server, tmp_path, width):
    now = datetime.fromisoformat("2026-11-20T12:00:00+01:00")
    destination = tmp_path / "copias-sincronizadas"
    with browser.new_page(viewport={"width": width, "height": 850}) as page:
        with server(now) as (base, _):
            page.goto(base + "/seguimiento/nuevo")
            page.get_by_label("Título del seguimiento").fill("Contexto protegido")
            page.get_by_label("Descripción del seguimiento").fill("Conservar sin fecha ni prioridad.")
            page.get_by_role("button", name="Guardar seguimiento", exact=True).click()
            task_path = page.url.removeprefix(base)
            page.locator("nav").get_by_role("link", name="Configuración", exact=True).click()
            page.get_by_role("link", name="Gestionar copias de seguridad", exact=True).click()
            expect(page.get_by_text("Última copia creada", exact=False)).to_be_visible()
            page.get_by_role("button", name="Crear copia ahora", exact=True).click()
            expect(page.get_by_role("status")).to_have_text("Copia de seguridad creada.")
            manual = page.locator(".backup-entry").filter(
                has=page.get_by_role("heading", name=re.compile("^Manual")))
            with page.expect_download() as pending:
                manual.get_by_role("link", name="Descargar copia", exact=True).click()
            download = pending.value
            downloaded = tmp_path / download.suggested_filename
            download.save_as(downloaded)
            page.goto(base + "/seguimiento/nuevo")
            page.get_by_label("Título del seguimiento").fill("Posterior a la copia")
            page.get_by_role("button", name="Guardar seguimiento", exact=True).click()
            page.goto(base + "/configuracion/copias")
            page.get_by_label("Carpeta para las copias", exact=True).fill(str(destination))
            page.get_by_role("button", name="Guardar carpeta y probar", exact=True).click()
            expect(page.get_by_role("status")).to_contain_text("Carpeta de destino guardada")
            page.get_by_label("Archivo de copia de GELM", exact=True).set_input_files(downloaded)
            page.get_by_role("checkbox").check()
            page.get_by_role("button", name="Restaurar copia", exact=True).click()
            expect(page.get_by_role("status")).to_contain_text("Datos restaurados")
            expect(page.get_by_label("Carpeta para las copias", exact=True)).to_have_value(str(destination))
            expect(page.get_by_role("heading", name=re.compile("^Antes de restaurar"))).to_be_visible()
            assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
            page.goto(base + "/seguimiento")
            expect(page.get_by_role("link", name="Contexto protegido", exact=True)).to_be_visible()
            expect(page.get_by_role("link", name="Posterior a la copia", exact=True)).to_have_count(0)
            page.goto(base + task_path)
            expect(page.locator("p.prose").filter(has_text="Conservar sin fecha ni prioridad.")).to_be_visible()
        with server(now) as (restarted, _):
            page.goto(restarted + task_path)
            expect(page.get_by_role("heading", name="Contexto protegido", exact=True)).to_be_visible()
            page.goto(restarted + "/configuracion/copias")
            expect(page.get_by_label("Carpeta para las copias", exact=True)).to_have_value(str(destination))
            expect(page.get_by_role("heading", name=re.compile("^Antes de restaurar"))).to_be_visible()
            assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
