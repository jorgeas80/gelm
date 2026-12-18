for (const area of document.querySelectorAll("[data-attachment-upload]")) {
  const form = area.closest("form");
  const input = area.querySelector('input[type="file"]');
  const token = area.querySelector('[name="attachment_token"]').value;
  const list = area.querySelector("[data-pending-files]");
  const status = area.querySelector("[data-upload-status]");
  const dismiss = area.querySelector("[data-dismiss-upload-error]");
  let pending = Promise.resolve();
  let failed = false;
  let active = 0;
  let submitting = false;
  const csrf = form.querySelector('[name="csrf"]').value;

  function show(files) {
    list.replaceChildren();
    for (const file of files) {
      const item = document.createElement("li");
      item.textContent = `${file.filename} · ${(file.size / 1024).toFixed(1)} KB `;
      const remove = document.createElement("button");
      remove.type = "button";
      remove.className = "secondary";
      remove.textContent = "Quitar";
      remove.setAttribute("aria-label", `Quitar adjunto ${file.filename}`);
      remove.addEventListener("click", () => queue(async () => {
        const data = new FormData();
        data.set("csrf", csrf);
        data.set("attachment_token", token);
        const response = await fetch(`/adjuntos/borradores/${encodeURIComponent(file.id)}/quitar`, { method: "POST", body: data });
        const result = await read(response);
        show(result.files);
      }));
      item.append(remove);
      list.append(item);
    }
  }

  async function read(response) {
    if (!response.ok) {
      const result = response.headers.get("content-type")?.includes("application/json") ? await response.json() : null;
      throw new Error(result?.error || "No se guardaron los adjuntos. Vuelve a abrir el formulario antes de continuar.");
    }
    return response.json();
  }

  function queue(action) {
    active += 1;
    pending = pending.then(async () => {
      status.textContent = "Preparando adjuntos…";
      status.classList.remove("error");
      try {
        await action();
        failed = false;
        dismiss.hidden = true;
        status.textContent = "Adjuntos preparados. Se vincularán al guardar.";
      } catch (error) {
        failed = true;
        dismiss.hidden = false;
        status.textContent = error.message;
        status.classList.add("error");
      } finally {
        active -= 1;
      }
    });
  }

  function upload(files) {
    if (!files.length) return;
    queue(async () => {
      if (files.some(file => file.size > 20 * 1024 * 1024)) {
        throw new Error("Un archivo supera los 20 MB. No se añadió ningún archivo de esta selección.");
      }
      const data = new FormData();
      data.set("csrf", csrf);
      data.set("attachment_token", token);
      for (const file of files) data.append("files", file);
      const result = await read(await fetch(area.dataset.stageUrl, { method: "POST", body: data }));
      show(result.files);
      input.value = "";
    });
  }

  input.addEventListener("change", () => upload([...input.files]));
  dismiss.addEventListener("click", () => {
    failed = false;
    input.value = "";
    dismiss.hidden = true;
    status.textContent = "Selección fallida descartada. Los archivos preparados anteriormente se conservan.";
    status.classList.remove("error");
  });
  show([...list.children].map(item => ({
    id: item.dataset.fileId, filename: item.dataset.fileName, size: Number(item.dataset.fileSize),
  })));
  form.addEventListener("paste", event => {
    if (!(event.target.matches("textarea") || area.contains(event.target))) return;
    const images = [...(event.clipboardData?.items || [])]
      .filter(item => item.kind === "file" && item.type.startsWith("image/"))
      .map(item => item.getAsFile()).filter(Boolean);
    if (!images.length) return;
    event.preventDefault();
    upload(images.map((file, index) => {
      const extensions = { "image/png": "png", "image/jpeg": "jpg", "image/webp": "webp", "image/gif": "gif" };
      return new File([file], `captura-${Date.now()}-${index + 1}.${extensions[file.type] || "img"}`, { type: file.type });
    }));
  });
  form.addEventListener("submit", async event => {
    if (form.dataset.attachmentsReady === "true") {
      delete form.dataset.attachmentsReady;
      submitting = false;
      return;
    }
    if (!active && !failed) return;
    event.preventDefault();
    if (submitting) return;
    submitting = true;
    const submitter = event.submitter;
    let waiting;
    do {
      waiting = pending;
      await waiting;
    } while (waiting !== pending);
    if (failed) {
      status.textContent += " Selecciona de nuevo un archivo válido antes de guardar.";
      submitting = false;
      return;
    }
    form.dataset.attachmentsReady = "true";
    setTimeout(() => form.requestSubmit(submitter), 0);
  });
}
