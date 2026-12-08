const metricForm = document.querySelector("#metric-form");
const kind = metricForm.elements.kind;

function showMetricFields() {
  for (const fields of metricForm.querySelectorAll("[data-kind]")) {
    const active = fields.dataset.kind === kind.value;
    fields.hidden = !active;
    for (const control of fields.querySelectorAll("input, select")) {
      control.disabled = !active;
    }
  }
}

kind.addEventListener("change", showMetricFields);
showMetricFields();
