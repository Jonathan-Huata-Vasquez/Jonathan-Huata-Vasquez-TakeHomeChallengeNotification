# API de notificaciones
[![CircleCI](https://dl.circleci.com/status-badge/img/gh/Jonathan-Huata-Vasquez/Jonathan-Huata-Vasquez-TakeHomeChallengeNotification/tree/master.svg?style=svg&circle-token=CCIPRJ_C2UNgzGrcQSyMxAjPcWBMp_b7811ea4425aef15836f12360fe6293b9020323a)](https://dl.circleci.com/status-badge/redirect/gh/Jonathan-Huata-Vasquez/Jonathan-Huata-Vasquez-TakeHomeChallengeNotification/tree/master)

[![Coverage Status](https://coveralls.io/repos/github/Jonathan-Huata-Vasquez/Jonathan-Huata-Vasquez-TakeHomeChallengeNotification/badge.svg)](https://coveralls.io/github/Jonathan-Huata-Vasquez/Jonathan-Huata-Vasquez-TakeHomeChallengeNotification)

API REST para que usuarios registrados creen, editen, eliminen, consulten y reenvíen sus propias notificaciones por **Email, SMS o Push**, con las validaciones propias de cada canal.

El envío al proveedor se simula y corre en segundo plano después de guardar la notificación; cada intento queda registrado con su estado (en curso, exitoso o fallido), y los fallidos se pueden reenviar. Todo se levanta con Docker, sin instalar Python en la máquina.

## Funcionalidades

**Usuarios**
- Registrar usuarios con email y contraseña (la contraseña se guarda con hash Argon2).
- Iniciar sesión y obtener un token de acceso (JWT) para el resto de los pedidos.

**Notificaciones**
- Crear notificaciones por Email, SMS o Push, validadas según el canal: formato de email, teléfono en formato internacional (E.164) y SMS de hasta 160 caracteres, o token del dispositivo.
- Listar las notificaciones propias, de la más nueva a la más vieja.
- Ver una notificación.
- Editar una notificación: se guarda como una versión nueva y se vuelve a enviar. Una edición sin cambios se rechaza.
- Eliminar una notificación (borrado lógico). No se permite mientras tenga un envío en curso.
- Cada usuario ve y modifica solo sus propias notificaciones.

**Envíos**
- Cada notificación se envía en segundo plano después de guardarse; la respuesta no espera al envío.
- Cada intento queda registrado con su estado: en curso, exitoso o fallido, con el error.
- Reenviar una notificación cuyo último envío falló.
- Consultar el historial de envíos de una notificación.
- Simular un fallo del proveedor escribiendo `[FAIL]` en el contenido: el primer intento falla y el reenvío sale bien.

## Requisitos previos

- Docker y Docker Compose (sin `sudo`)
- Bash (en Windows, Git Bash)
- Puertos libres: `8000` (API), `5432` (base de datos) y `5433` (base de pruebas)

## Cómo levantar la app

```bash
chmod +x up_dev.sh   # solo la primera vez
./up_dev.sh
```

Crea el `.env` a partir de `.env.example` si no existe, aplica las migraciones y levanta la API en http://localhost:8000/docs. Se detiene con `Ctrl+C`.

## Cómo correr las pruebas

```bash
chmod +x up_test.sh   # solo la primera vez
./up_test.sh
```

Corre todas las pruebas (unitarias y de integración contra la API completa) dentro de contenedores, con una base de datos propia que se crea vacía y se borra al terminar. No afecta a la base de desarrollo. Al final muestra la cobertura por archivo y deja los reportes en `test-results/`: `junit.xml` con el resultado de cada prueba y `coverage.xml` con la cobertura. El script termina con el código de salida de `pytest`: `0` si todas pasaron.

## Áreas a mejorar

- **Frontend:** una interfaz en React para login, lista, alta y edición, y el botón de reenviar.
- **Simulación fuera de la API:** mover la simulación del envío a un servicio aparte (por ejemplo, Mailpit para email), para que los canales hagan llamadas HTTP o SMTP reales y se puedan probar fallos de red.
- **Envíos que no se pierden:** con el patrón *outbox*, el aviso de envío se guarda en la misma transacción que la notificación y se publica después, así sobrevive a una caída del proceso.
- **Paginación** en la lista de notificaciones y en el historial de envíos.
- **Autenticación:** delegarla en Keycloak, que resuelve el registro, el login, la renovación y la revocación de tokens.
- **Imagen de producción:** sin dependencias de desarrollo, con un usuario sin privilegios y construida en varias etapas para que quede más chica.
- **Más pruebas unitarias:** por ejemplo, del caso de uso de envío ante un error inesperado, que hoy no cubre ninguna prueba.

## Errores a corregir

**Pedidos simultáneos**
- **Reenvío doble:** dos reenvíos casi simultáneos responden los dos `202`. La base deja pasar un solo envío, pero el segundo pedido debería recibir `409`.
- **Eliminar mientras arranca un envío:** si se elimina una notificación justo después de crearla o editarla, el envío puede arrancar igual y mandar el mensaje de una notificación ya eliminada. La verificación de "hay un envío en curso" y el borrado no son atómicos.

**Otros**
- **Envíos trabados "en curso":** si el proceso se cae a mitad de un envío, ese envío queda en curso para siempre, y la notificación ya no se puede eliminar ni reenviar. Se corrige dando por fallido un envío en curso que supere un tiempo límite.
- **Documentación de errores:** la documentación interactiva (`/docs`) muestra `422` como respuesta de validación, pero la API responde `400`.
- **Validación de SMS:** se valida el formato internacional del número, pero no su largo según el país, y el límite de 160 caracteres no contempla emojis (con ellos, un SMS admite 70).

## Tecnologías

| Rol | Tecnología | Versión |
|---|---|---|
| Lenguaje | Python | 3.13 |
| Framework web | FastAPI | 0.142.2 |
| Validación y configuración | Pydantic / pydantic-settings | 2.13.5 / 2.15.0 |
| Base de datos | PostgreSQL | 17 |
| ORM | SQLAlchemy (async) | 2.0.54 |
| Driver de PostgreSQL | asyncpg | 0.32.0 |
| Migraciones | Alembic | 1.20.0 |
| Autenticación (JWT) | PyJWT | 2.15.1 |
| Hash de contraseñas | argon2-cffi | 25.1.0 |
| Identificadores (UUID v7) | uuid-utils | 1.0.0 |
| Gestor de dependencias | uv | 0.11.32 |
| Contenedores | Docker y Docker Compose | — |
| Integración continua | CircleCI | — |
| Pruebas | pytest / pytest-asyncio / HTTPX | 9.1.1 / 1.4.0 / 0.28.1 |
| Linter y formateador | Ruff | 0.16.10 |
| Tipado estático | mypy | 2.4.0 |
| Reglas de arquitectura | import-linter | 2.15 |

## Decisiones tomadas

**Arquitectura**
- **Monolito modular con Clean Architecture:** el código se divide en módulos (`user`, `notification`, `delivery`, `channels`) y, dentro de cada uno, en capas cuyas dependencias apuntan hacia el dominio. Así un cambio de framework o de base de datos no toca las reglas de negocio. `import-linter` verifica que se respeten.
- **CQRS:** la escritura usa entidades y repositorios; la lectura usa consultas que arman directamente lo que se muestra, como una notificación junto con su versión actual.
- **FastAPI:** es async de forma nativa, valida la entrada con Pydantic y genera la documentación interactiva sola.

**Datos**
- **PostgreSQL:** se eligió una base relacional para guardar cada notificación junto con su versión en una sola transacción.
- **SQLAlchemy 2.0 (async) y Alembic:** son el ORM y la herramienta de migraciones más usados en Python, así que es fácil encontrar documentación y gente que los conozca. Es async de punta a punta porque el envío es una llamada de red.
- **Versiones inmutables:** editar una notificación crea una versión nueva, y cada envío guarda con qué versión se hizo. El historial siempre muestra qué se envió de verdad.
- **Borrado lógico e ids UUID v7:** lo eliminado se conserva para el historial, y los ids no se pueden adivinar ni enumerar desde afuera.

**Envíos**
- **Envío en segundo plano:** se dispara con las tareas en segundo plano de FastAPI, después de guardar, así la respuesta no espera al proveedor. Se eligió sobre una cola externa por simplicidad.
- **Un registro por intento:** reenviar crea un envío nuevo en lugar de modificar el anterior, y el número de intento sale de contar los envíos de esa versión.
- **Canales con el patrón Strategy:** cada canal tiene su propia validación y su propio envío detrás de una interfaz común. Agregar un canal nuevo no modifica los existentes.
- **Simulación determinista:** `[FAIL]` en el contenido hace fallar el primer intento, para poder demostrar el reenvío siempre con el mismo caso.

**Seguridad**
- **JWT y Argon2:** el token se verifica sin consultar la base. La verificación quedó aislada para poder delegarla en Keycloak cambiando un solo lugar.
- **Login con JSON y `Bearer`:** se descartó el flujo de contraseña de OAuth2, que el estándar actual desaconseja (RFC 9700).
- **Errores que no revelan datos:** una notificación inexistente, eliminada o ajena responde el mismo `404`; el login responde el mismo `401` para email desconocido y contraseña incorrecta; los errores de validación no repiten los valores recibidos, para no devolver contraseñas.

**Infraestructura y pruebas**
- **Docker y uv:** para que el proyecto se levante igual en cualquier máquina con un solo comando, con las versiones exactas del lock.
- **Pruebas de integración contra PostgreSQL real:** corren en su propio stack, con una base descartable, y prueban la API completa por HTTP en lugar de reemplazar piezas con mocks.
- **CircleCI con máquina virtual:** cada push corre en paralelo las verificaciones de calidad, las pruebas y las migraciones sobre una base vacía. Usa una máquina virtual con Docker para correr las verificaciones igual que localmente, sin configurar secretos.

## Rutas

Con la app levantada:

- [Documentación interactiva (Swagger UI)](http://localhost:8000/docs): permite probar cada endpoint desde el navegador.
- [Documentación de referencia (ReDoc)](http://localhost:8000/redoc)
- [Esquema OpenAPI](http://localhost:8000/openapi.json)

Todos los endpoints, salvo registro, login y salud, requieren el encabezado `Authorization: Bearer <token>`. En Swagger UI se carga con el botón **Authorize**.

| Método | Ruta | Qué hace | Respuestas |
|---|---|---|---|
| `GET` | `/health` | estado de la API | `200` |
| `POST` | `/auth/register` | registrar un usuario | `201` · `400` · `409` email ya registrado |
| `POST` | `/auth/login` | iniciar sesión y obtener el token | `200` · `401` |
| `GET` | `/auth/me` | id del usuario del token | `200` · `401` |
| `POST` | `/notifications` | crear una notificación | `201` · `400` |
| `GET` | `/notifications` | listar las propias | `200` |
| `GET` | `/notifications/{id}` | ver una | `200` · `404` |
| `PUT` | `/notifications/{id}` | editar (crea una versión nueva) | `200` · `400` inválida o sin cambios · `404` |
| `DELETE` | `/notifications/{id}` | eliminar | `204` · `404` · `409` con un envío en curso |
| `POST` | `/notifications/{id}/resends` | reenviar | `202` · `404` · `409` si el último envío no falló |
| `GET` | `/notifications/{id}/deliveries` | historial de envíos | `200` · `404` |

## Variables de entorno

Se definen en un archivo `.env` en la raíz. `up_dev.sh` lo crea a partir de `.env.example` la primera vez, con valores que sirven para desarrollo local; en cualquier otro entorno hay que cambiarlos.

| Variable | Para qué |
|---|---|
| `POSTGRES_USER` | usuario de la base de datos |
| `POSTGRES_PASSWORD` | contraseña de la base de datos |
| `POSTGRES_DB` | nombre de la base de datos |
| `DATABASE_URL` | conexión de la API a la base cuando se corre fuera de Docker; dentro de Docker se arma sola con las tres anteriores |
| `JWT_SECRET_KEY` | clave con la que se firman los tokens |

Las pruebas no usan el `.env`: su base y su clave son propias del stack de pruebas y están en `docker-compose.test.yml`.
