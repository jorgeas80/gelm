for (const selector of document.querySelectorAll(".tag-selector")) {
  const query = selector.querySelector("[data-tag-query]");
  const color = selector.querySelector("[data-tag-new-color]");
  const create = selector.querySelector("[data-tag-create]");
  const selected = selector.querySelector(".tag-selected");
  const options = [...selector.querySelectorAll("[data-tag-option]")];
  const normalize = value => value.trim().normalize("NFC").toLowerCase();
  const removeButton = (name, action) => {
    const button = document.createElement("button");
    button.type = "button";
    button.className = "secondary";
    button.textContent = "\u00d7";
    button.setAttribute("aria-label", "Quitar etiqueta del borrador " + name);
    button.addEventListener("click", action);
    return button;
  };
  const refreshSelection = () => {
    for (const chip of selected.querySelectorAll("[data-selected-tag]")) chip.remove();
    for (const option of options) {
      const checkbox = option.querySelector("input");
      if (!checkbox.checked) continue;
      const wrapper = document.createElement("span");
      wrapper.dataset.selectedTag = checkbox.value;
      wrapper.className = "tag-staged";
      const chip = option.querySelector(".tag-option-chip").cloneNode(true);
      chip.className = "tag-chip";
      wrapper.append(chip);
      wrapper.append(removeButton(option.dataset.name, () => {
        checkbox.checked = false;
        refreshSelection();
      }));
      selected.append(wrapper);
    }
  };
  const filter = () => {
    const text = normalize(query.value);
    for (const option of options) option.hidden = !normalize(option.dataset.name).includes(text);
    selector.querySelector("[data-tag-empty]").hidden = options.some(option => !option.hidden);
    create.disabled = !text;
    const exact = options.some(option => normalize(option.dataset.name) === text);
    create.textContent = (exact ? "Seleccionar " : "Crear ") + (text ? "\u00ab" + query.value.trim() + "\u00bb" : "etiqueta");
  };
  const chooseQuery = () => {
    const name = query.value.trim();
    if (!name) return;
    const exact = options.find(option => normalize(option.dataset.name) === normalize(name));
    if (exact) {
      exact.querySelector("input").checked = true;
      refreshSelection();
    } else if (![...selected.querySelectorAll('[name="tag_name"]')].some(input => normalize(input.value) === normalize(name))) {
      const wrapper = document.createElement("span");
      wrapper.className = "tag-staged";
      wrapper.dataset.newTag = "";
      for (const [field, value] of [["tag_name", name], ["tag_color", color.value]]) {
        const input = document.createElement("input");
        input.type = "hidden";
        input.name = field;
        input.value = value;
        wrapper.append(input);
      }
      const chip = document.createElement("span");
      chip.className = "tag-chip";
      chip.textContent = name;
      chip.style.backgroundColor = color.value;
      wrapper.append(chip, removeButton(name, () => wrapper.remove()));
      selected.append(wrapper);
    }
    query.value = "";
    color.value = "";
    filter();
  };
  for (const wrapper of selector.querySelectorAll("[data-new-tag], [data-unavailable-tag]")) {
    wrapper.querySelector("[data-remove-tag]").addEventListener("click", () => wrapper.remove());
    const savedColor = wrapper.querySelector('[name="tag_color"]');
    if (savedColor) wrapper.querySelector(".tag-chip").style.backgroundColor = savedColor.value;
  }
  for (const option of options) {
    option.querySelector("input").addEventListener("change", () => {
      refreshSelection();
      query.value = "";
      filter();
    });
  }
  query.addEventListener("input", filter);
  query.addEventListener("keydown", event => {
    if (event.key === "Enter") {
      event.preventDefault();
      chooseQuery();
    } else if (event.key === "Escape") {
      event.preventDefault();
      const details = selector.querySelector("details");
      details.open = false;
      details.querySelector("summary").focus();
    }
  });
  create.hidden = false;
  create.addEventListener("click", () => { chooseQuery(); query.focus(); });
  selector.closest("form").addEventListener("submit", chooseQuery);
  refreshSelection();
  filter();
}
