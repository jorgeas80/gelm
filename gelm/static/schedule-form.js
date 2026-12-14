for (const form of document.querySelectorAll("form:has([data-schedule-frequency])")) {
  const frequency = form.querySelector("[data-schedule-frequency]");
  const update = () => {
    form.querySelector("[data-weekly]").hidden = frequency.value !== "weekly";
    form.querySelector("[data-monthly]").hidden = frequency.value !== "monthly";
    for (const input of form.querySelectorAll("[data-weekly] input")) input.disabled = frequency.value !== "weekly";
    const interval = form.querySelector('[name="month_interval"]');
    interval.disabled = frequency.value !== "monthly";
    interval.required = frequency.value === "monthly";
  };
  frequency.addEventListener("change", update);
  update();
}
