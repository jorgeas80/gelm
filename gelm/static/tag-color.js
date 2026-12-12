for (const picker of document.querySelectorAll(".tag-color-picker")) {
  const color = picker.querySelector('input[type="color"]');
  const withoutColor = picker.querySelector('input[type="checkbox"]');
  const options = picker.querySelectorAll("[data-color]");
  const update = () => {
    for (const option of options) {
      option.setAttribute("aria-pressed", String(!withoutColor.checked && option.dataset.color === color.value));
    }
  };
  color.addEventListener("input", () => { withoutColor.checked = false; update(); });
  withoutColor.addEventListener("change", update);
  for (const option of options) {
    option.addEventListener("click", () => {
      color.value = option.dataset.color;
      withoutColor.checked = false;
      update();
    });
  }
  update();
}
