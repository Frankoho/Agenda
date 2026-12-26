# Agenda

Agenda personal que reúne clases, turnos de trabajo, entregas y planes en una sola pantalla, y avisa cuando dos cosas se cruzan.

![Captura de la agenda con datos de ejemplo](docs/captura.png)

## Por qué la hice

Estudio y trabajo por turnos que cambian cada semana. Necesitaba ver de un vistazo si un turno chocaba con una clase y qué entregas tenía pendientes.

## Qué hace

- Muestra lo de hoy y la semana completa, con un color para cada tipo de evento.
- Marca en rojo los eventos que se cruzan y dice con cuál chocan.
- Repite un evento cada semana hasta la fecha que elijas.
- Lista las entregas pendientes y permite marcarlas como hechas.
- Se adapta a la pantalla del celular.

## Tecnologías

- **Python y FastAPI** para la API
- **SQLite** para guardar los eventos
- **HTML, CSS y JavaScript**, sin frameworks, para la pantalla

## Cómo usarla

Necesitas Python 3.10 o superior.

```
git clone https://github.com/Frankoho/Agenda.git
cd Agenda
python -m pip install -r requirements.txt
python -m uvicorn main:app --reload
```

Abre `http://127.0.0.1:8000`. La base de datos se crea sola la primera vez.

La documentación de la API queda en `http://127.0.0.1:8000/docs`.

## Cómo está organizada

| Archivo | Qué hace |
|---|---|
| `calendario.py` | Lee y escribe en la base de datos |
| `main.py` | Recibe las peticiones y valida los datos |
| `index.html` | La pantalla |

## Rutas de la API

| Método | Ruta | Qué hace |
|---|---|---|
| GET | `/eventos` | Lista todos los eventos |
| POST | `/eventos` | Crea un evento, o uno por semana si se repite |
| PUT | `/eventos/{id}/hecho` | Marca o desmarca un evento como hecho |
| DELETE | `/eventos/{id}` | Borra un evento |

## Lo que sigue

- [ ] Inicio de sesión
- [ ] Publicarla en internet
- [ ] Instalarla en el celular como PWA
- [ ] Notificaciones de entregas
- [ ] Agregar eventos por voz
