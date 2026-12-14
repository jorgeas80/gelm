const fields = [...document.querySelectorAll("[data-inline-field]")];

function showEditor(field, editing) {
  const form = field.querySelector("[data-inline-form]");
  field.querySelector("[data-inline-display]").hidden = editing;
  form.hidden = !editing;
  fields.forEach(other => {
    other.querySelector("[data-inline-edit]").hidden = editing && other !== field;
  });
  if (editing) form.querySelector("input:not([type=hidden]), textarea").focus();
  else field.querySelector("[data-inline-edit]").focus();
}

fields.forEach(field => {
  const form = field.querySelector("[data-inline-form]");
  field.querySelector("[data-inline-edit]").addEventListener("click", event => {
    event.preventDefault();
    showEditor(field, true);
  });
  function cancel(event) {
    event.preventDefault();
    form.reset();
    form.querySelector("input:not([type=hidden]), textarea").value = JSON.parse(form.dataset.original);
    const error = document.querySelector("[data-content-error]");
    if (error) error.hidden = true;
    showEditor(field, false);
  }
  field.querySelector("[data-inline-cancel]").addEventListener("click", cancel);
  form.addEventListener("keydown", event => {
    if (event.key === "Escape") cancel(event);
  });
  if (!form.hidden) showEditor(field, true);
});

document.querySelectorAll("[data-auto-submit]").forEach(form => {
  form.querySelector("button").hidden = true;
  form.querySelector("select").addEventListener("change", () => form.requestSubmit());
});

document.querySelectorAll("[data-commitment]").forEach(form => {
  const input = form.querySelector('[name="due"]');
  const button = form.querySelector("button");
  function update() {
    button.hidden = input.value === input.defaultValue;
  }
  input.addEventListener("input", update);
  input.addEventListener("change", update);
  update();
});

const checklistFilter = document.querySelector("[data-checklist-filter]");
if (checklistFilter) {
  const input = checklistFilter.querySelector("input");
  const checklist = document.querySelector("#task-checklist");
  const rows = [...checklist.querySelectorAll("[data-item]")];
  const empty = document.querySelector("[data-checklist-empty]");
  function updateChecklist() {
    let visible = 0;
    for (const row of rows) {
      row.hidden = input.checked && row.dataset.pending !== "true";
      if (!row.hidden) visible++;
    }
    checklist.hidden = visible === 0;
    empty.hidden = visible !== 0;
  }
  function resetChecklist() {
    input.checked = false;
    updateChecklist();
  }
  input.addEventListener("change", updateChecklist);
  window.addEventListener("pageshow", resetChecklist);
  resetChecklist();
  checklistFilter.hidden = false;
}
