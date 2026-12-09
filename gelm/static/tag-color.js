for (const picker of document.querySelectorAll(".tag-color-picker")) {
  const wheel = picker.querySelector(".tag-wheel");
  const color = picker.querySelector('input[type="color"]');
  const withoutColor = picker.querySelector('input[type="checkbox"]');
  wheel.hidden = false;
  color.addEventListener("input", () => { withoutColor.checked = false; });
  wheel.addEventListener("pointerdown", event => {
    const rect = wheel.getBoundingClientRect();
    const x = event.clientX - rect.left - rect.width / 2;
    const y = event.clientY - rect.top - rect.height / 2;
    const saturation = Math.min(1, Math.hypot(x, y) / (rect.width / 2));
    const hue = (Math.atan2(x, -y) * 180 / Math.PI + 360) % 360;
    const component = offset => {
      const k = (offset + hue / 60) % 6;
      const value = 1 - saturation * Math.max(0, Math.min(k, 4 - k, 1));
      return Math.round(value * 255).toString(16).padStart(2, "0");
    };
    color.value = "#" + component(5) + component(3) + component(1);
    withoutColor.checked = false;
  });
}
