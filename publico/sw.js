// Corre en segundo plano: recibe los avisos aunque la app esté cerrada.
self.addEventListener("push", ev => {
  const aviso = ev.data ? ev.data.json() : { titulo: "Agenda", texto: "Tienes un aviso." };
  ev.waitUntil(self.registration.showNotification(aviso.titulo, {
    body: aviso.texto,
    icon: "/publico/icono-192.png",
  }));
});

// Al tocar el aviso, abre la agenda
self.addEventListener("notificationclick", ev => {
  ev.notification.close();
  ev.waitUntil(clients.matchAll({ type: "window" }).then(
    abiertas => (abiertas.length ? abiertas[0].focus() : clients.openWindow("/"))));
});
