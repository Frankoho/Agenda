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
- Avisa en el celular 7 días antes, 2 días antes y el mismo día de cada entrega.
- Entiende frases dictadas, como "entrega de Salud Pública el jueves a las 6", y llena el formulario.
- Pide usuario y contraseña, y frena los intentos repetidos.
- Se instala en el celular como una app.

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
python crear_usuario.py
python -m uvicorn main:app --reload
```

Abre `http://127.0.0.1:8000`. La base de datos se crea sola la primera vez.

La documentación de la API queda en `http://127.0.0.1:8000/docs`.

## Cómo está organizada

| Archivo | Qué hace |
|---|---|
| `calendario.py` | Lee y escribe en la base de datos |
| `main.py` | Recibe las peticiones y valida los datos |
| `claves.py` | Protege las contraseñas con sal y scrypt |
| `crear_usuario.py` | Crea un usuario desde la terminal |
| `index.html` y `entrar.html` | Las pantallas |
| `avisar.py` | Manda los avisos; lo corre GitHub cada mañana |
| `publico/dictado.js` | Convierte una frase en los datos de un evento |
| `publico/` | Logo, íconos y la ficha de la app |
| `.github/workflows/publicar.yml` | Sube cada cambio al servidor |

## Rutas de la API

| Método | Ruta | Qué hace |
|---|---|---|
| GET | `/eventos` | Lista todos los eventos |
| POST | `/eventos` | Crea un evento, o uno por semana si se repite |
| PUT | `/eventos/{id}/hecho` | Marca o desmarca un evento como hecho |
| PUT | `/eventos/{id}` | Cambia un evento |
| DELETE | `/eventos/{id}` | Borra un evento |
| POST | `/entrar` | Inicia la sesión |
| POST | `/salir` | Cierra la sesión |

Todas las rutas de eventos piden haber entrado antes.

## Lo que aprendí

Este es uno de los proyectos que hago para autoformarme. Busqué crear algo útil para mi vida diaria que también me permitiera avanzar y ganar experiencia en distintas áreas de sistemas.

- **Repasar lo visto en la carrera en un proyecto real.** Usé ciclos, condiciones, funciones y consultas SQL para resolver un problema mío, no un ejercicio.
- **Leer los errores en vez de asustarme.** Varias veces la app no arrancó por un espacio de más, unos paréntesis o una llave que faltaba. Aprendí a buscar el archivo y la línea en el mensaje.
- **Usar Git y GitHub con mis proyectos.** Aprendí a guardar versiones, a subirlas y a dejar afuera los archivos con datos personales.

## Lo que sigue

- [x] Inicio de sesión
- [x] Publicarla en internet
- [x] Instalarla en el celular como PWA
- [x] Publicación automática con GitHub Actions
- [x] Notificaciones de entregas
- [x] Agregar eventos por voz
