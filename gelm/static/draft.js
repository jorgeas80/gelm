const rows = document.querySelector("#rows");
document.querySelector("#add").addEventListener("click", () => {
  rows.append(document.querySelector("#row-template").content.cloneNode(true));
  rows.lastElementChild.querySelector("input").focus();
});
rows.addEventListener("click", event => {
  if (event.target.matches("[data-remove]")) event.target.closest("fieldset").remove();
});
