// Releer el servidor también recupera los cambios hechos desde otra pestaña.
function refresh() {
  if (!document.hidden) window.location.reload();
}
function syncDay() {
  const now = new Date();
  const localDay = [now.getFullYear(), String(now.getMonth() + 1).padStart(2, "0"),
                    String(now.getDate()).padStart(2, "0")].join("-");
  const displayed = document.querySelector("time[datetime]").dateTime;
  // La respuesta puede haber cruzado la medianoche durante la navegación.
  // Un navegador con otra zona horaria solo necesita revalidar una vez.
  const mismatch = displayed + "/" + localDay;
  if (displayed !== localDay && sessionStorage.getItem("gelm.dayCheck") !== mismatch) {
    sessionStorage.setItem("gelm.dayCheck", mismatch);
    refresh();
  }
  const midnight = new Date(now);
  midnight.setHours(24, 0, 0, 0);
  window.setTimeout(refresh, midnight - now);
}
syncDay();
window.addEventListener("focus", refresh);
document.addEventListener("visibilitychange", refresh);
window.addEventListener("pageshow", event => {
  if (event.persisted) refresh();
});
