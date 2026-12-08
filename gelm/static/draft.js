const rows = document.querySelector("#rows");
let nextKey = 0;

function refreshRequirements() {
  const elements = [...rows.children];
  const keys = new Set(elements.map(row => row.querySelector('[name="item_key"]').value));
  elements.forEach(row => {
    const field = row.querySelector('[name="item_key"]');
    if (!field.value) {
      do { field.value = `elemento-${nextKey++}`; } while (keys.has(field.value));
      keys.add(field.value);
    }
  });
  elements.forEach(row => {
    const key = row.querySelector('[name="item_key"]').value;
    const container = row.querySelector("[data-requirements]");
    const selected = new Set([...row.querySelectorAll("[data-selected], :checked")].map(input => input.value));
    row.querySelectorAll("[data-selected]").forEach(input => input.remove());
    container.replaceChildren();
    elements.forEach((candidate, index) => {
      if (candidate === row) return;
      const label = document.createElement("label");
      const input = document.createElement("input");
      input.type = "checkbox";
      input.name = "require_" + key;
      input.value = candidate.querySelector('[name="item_key"]').value;
      input.checked = selected.has(input.value);
      label.append(input, candidate.querySelector('[name="item_title"]').value || `Elemento ${index + 1}`);
      container.append(label);
    });
  });
}

refreshRequirements();
document.querySelector("#add").addEventListener("click", () => {
  rows.append(document.querySelector("#row-template").content.cloneNode(true));
  refreshRequirements();
  rows.lastElementChild.querySelector('[name="item_title"]').focus();
});
rows.addEventListener("change", event => {
  if (event.target.name === "item_title") refreshRequirements();
});
rows.addEventListener("click", event => {
  if (event.target.matches("[data-remove]")) {
    event.target.closest("fieldset").remove();
    refreshRequirements();
  }
});
