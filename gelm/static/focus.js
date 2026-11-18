// Releer el servidor también recupera los cambios hechos desde otra pestaña.
function refresh() {
  if (!document.hidden) window.location.reload();
}
function nextMidnight() {
  const now = new Date();
  const midnight = new Date(now);
  midnight.setHours(24, 0, 0, 0);
  window.setTimeout(refresh, midnight - now);
}
nextMidnight();
window.addEventListener("focus", refresh);
document.addEventListener("visibilitychange", refresh);
window.addEventListener("pageshow", event => {
  if (event.persisted) refresh();
});
