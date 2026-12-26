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

## Lo que aprendí

- ## Lo que aprendí

- **Repasar lo visto en la carrera en un proyecto real.** Usé ciclos, condiciones, funciones y consultas SQL para resolver un problema mío, no un ejercicio.
- **Leer los errores en vez de asustarme.** Varias veces la app no arrancó por un espacio de más, unos paréntesis o una llave que faltaba. Aprendí a buscar el archivo y la línea en el mensaje.
- **Usar Git y GitHub con mis proyectos.** Aprendí a guardar versiones, a subirlas y a dejar afuera los archivos con datos personales.
-**Este es uno de los proyectos que realizo para autoformarme, busque crear algo que me sea útil para mi vida diario y que tambien me permita avanzar y ganar expericencia en distintas áereas dentro de sistemas**

## Lo que sigue

- [ ] Inicio de sesión
- [ ] Publicarla en internet
- [ ] Instalarla en el celular como PWA
- [ ] Notificaciones de entregas
- [ ] Agregar eventos por voz
