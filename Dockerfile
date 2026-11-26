FROM python:3.13-slim-trixie

# agrega /bin/uv y /bin/uvx
# COPY --from=<imagen> copia archivos de otra imagen. Docker descarga esa imagen, saca los archivos que pedís y los pone en la nuestra. 
# El resto de esa otra imagen no entra.
# Installing uv https://docs.astral.sh/uv/guides/integration/docker/#installing-uv
COPY --from=ghcr.io/astral-sh/uv:0.11.32 /uv /uvx /bin/

# le dice a uv que copie los archivos de la caché al .venv
ENV UV_LINK_MODE=copy

#crea la carpeta si no existe, sobre todo fija la carpeta de trabajo para lo que sigue
WORKDIR /app

# Dependencies: lock files visible only during this step, uv cache kept between builds
RUN --mount=type=cache,target=/root/.cache/uv \
    --mount=type=bind,source=uv.lock,target=uv.lock \
    --mount=type=bind,source=pyproject.toml,target=pyproject.toml \
    uv sync --locked --no-install-project


# copia solo esos dos archivos a /app
COPY pyproject.toml uv.lock ./

# Dependencies first: this layer only changes when the lock changes
#instala todas las dependencias, pero no el proyecto
RUN uv sync --locked --no-install-project

# Then the code: it changes often, so it goes last
#COPY <origen> <destino>
#copiá todo el proyecto a /app dentro de la imagen
COPY . .


# RUN ejecuta un comando mientras se construye la imagen, y guarda lo que ese comando cambió como una capa nueva. Por dentro, Docker hace esto:
#Arranca un contenedor temporal con la imagen tal como está hasta esa línea.
#Ejecuta el comando ahí adentro.
#Guarda los archivos que se crearon, cambiaron o borraron como una capa nueva.
#Descarta el contenedor temporal.
# conecta una carpeta de caché en la ruta donde uv guarda lo que descarga
RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --locked

# CMD dice qué comando ejecutar cada vez que arranca un contenedor creado a partir de la imagen.
#No corre al construir: docker build no lo ejecuta, solo lo guarda en la configuración de la imagen. Es la diferencia con RUN.
#Forma de lista (exec form, ["programa", "arg1", "arg2"]): Docker ejecuta el programa directamente, sin un shell en el medio. 
#Así, ese proceso es el principal del contenedor y recibe la señal de apagado cuando hacés docker stop, 
#y puede cerrar ordenadamente: terminar los pedidos en curso y cerrar las conexiones a la base.

ENV PATH="/app/.venv/bin:$PATH"
CMD ["fastapi","run"]
