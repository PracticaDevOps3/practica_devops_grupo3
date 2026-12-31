# Práctica DevOps – Grupo 3

Repositorio: https://github.com/PracticaDevOps3/practica_devops_grupo3
Participantes: Álvaro Álvarez, Raúl Martín, Moisés Gómez e Ignacio Vellella

## Metodología de Trabajo y Problemas
Nos hemos reunido periodicamente para coordinardos y repartir las tareas. También se han mantenido conversaciones por whatsApp para actualizar el estado de las tareas.

No hemos identificado ningún problema durante la realización del ejercicio.

## Configuración del repositorio:
- No se puede publicar directamente a la rama main, es necesario hacerlo a través de una Pull Request y que al menos una persona la apruebe. Además, es necesario que todas las Actions terminen de manera satisfactoria para poder mergear a main.

## Contenido

API REST de tipo CRUD para gestionar **estudiantes**, hecha con **FastAPI** y con **MongoDB** como base de datos. La aplicación se empaqueta en un contenedor Docker y se levanta junto a MongoDB con Docker Compose. Incluye tests automáticos con `pytest` que no necesitan una base de datos real.

## Estructura del proyecto

```
.
├── .github/
│   └── workflows/
│       ├── ci_construction.yml       # CI: Publica la imagen en Docker Hub al integrar en main
│       └── ci-integration.yml        # CI: tests y build de la imagen en cada PR a main
│       └── deploy.yml                # CD: Despliega la imagen de Docker Hub en Azure Container Apps.
├── tests/
│   ├── conftest.py      # Fixture con un MongoDB simulado (mongomock)
│   └── test_main.py     # Tests de los endpoints
├── main.py              # Aplicación FastAPI (endpoints, modelos y conexión a MongoDB)
├── requirements.txt     # Dependencias de Python (versiones fijadas, incluye las de test)
├── Dockerfile           # Imagen de la aplicación
├── docker-compose.yml   # Orquestación: app + MongoDB
├── .dockerignore        # Archivos que no se copian a la imagen
├── .gitignore
└── .gitattributes
```
```

## La aplicación (`main.py`)

- Se conecta a MongoDB usando la variable de entorno `MONGO_URI` (por defecto `mongodb://localhost:27017/`).
- Usa la base de datos `mydatabase` y la colección `students`.
- El log está en nivel `DEBUG`, con el formato `fecha - módulo - nivel - mensaje`.
- A cada estudiante nuevo se le asigna un identificador `id` (UUID v4) generado por la API. El `_id` interno de MongoDB nunca se devuelve en las respuestas.

### Modelo de datos

| Campo    | Tipo   | Validación          |
|----------|--------|---------------------|
| `id`     | string | UUID generado por la API (solo en las respuestas) |
| `nombre` | string | obligatorio, mínimo 3 caracteres |
| `email`  | string | obligatorio, mínimo 3 caracteres (no se comprueba que el formato sea de email) |
| `edad`   | int    | obligatorio, mayor o igual que 0 |

Si un dato no cumple la validación, la API responde `422 Unprocessable Entity`.

### Endpoints

| Método | Ruta                         | Qué hace                         | Respuestas |
|--------|------------------------------|----------------------------------|------------|
| GET    | `/`                          | Mensaje de bienvenida (`{"message": "CRUD API"}`) | 200 |
| GET    | `/estudiantes`               | Lista todos los estudiantes      | 200 |
| GET    | `/estudiantes/{estudiante_id}` | Devuelve un estudiante por su `id` | 200, 404 |
| POST   | `/estudiantes`               | Crea un estudiante               | 201, 422 |
| DELETE | `/estudiantes/{estudiante_id}` | Elimina un estudiante por su `id` | 204, 404 |
| PUT    | `/estudiantes/{estudiante_id}` | Actualiza un estudiante por su `id` | 200, 404, 422 |


La documentación interactiva generada por FastAPI está en `/docs` (Swagger UI) y en `/redoc`.

#### Ejemplo

```bash
curl -X POST http://localhost:8080/estudiantes \
  -H "Content-Type: application/json" \
  -d '{"nombre": "Ana Pérez", "email": "ana@example.com", "edad": 25}'
```

```json
{"id": "3f1c...", "nombre": "Ana Pérez", "email": "ana@example.com", "edad": 25}
```

## Docker

### `Dockerfile`

- Imagen base `python:3.13-slim`.
- Crea un usuario sin privilegios (`appuser`, UID 1000) y ejecuta la aplicación con él.
- Instala las dependencias de `requirements.txt` sin caché de pip y copia el código en `/app`.
- Expone el puerto **8080** y arranca la aplicación con `uvicorn main:app --host 0.0.0.0 --port 8080`.

### `docker-compose.yml`

Define dos servicios en una red bridge propia (`app-network`):

- **`app`**: se construye desde el `Dockerfile`, publica el puerto `8080:8080` y recibe `MONGO_URI=mongodb://mongo:27017/`. Espera a que MongoDB esté *healthy* antes de arrancar.
- **`mongo`**: imagen `mongo:7`, con un healthcheck (`db.adminCommand('ping')` vía `mongosh` cada 10 s). Los datos se guardan en el volumen `mongo_vol`, que se llama `my_database_volume` en Docker.

Los dos servicios tienen `restart: unless-stopped`.

## Cómo ejecutarlo

### Con Docker Compose (recomendado)

```bash
docker compose up --build
```

La API queda en <http://localhost:8080> y la documentación en <http://localhost:8080/docs>.

Para pararlo:

```bash
docker compose down        # mantiene los datos
docker compose down -v     # borra también el volumen de MongoDB
```

### En local, sin Docker

Necesitas un MongoDB accesible (por defecto en `localhost:27017`).

```bash
python -m venv .venv
source .venv/bin/activate      # en Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --reload --port 8080
```

## Tests

Los tests usan el `TestClient` de FastAPI y sustituyen la colección de MongoDB por una colección en memoria de **mongomock**, que se crea de nuevo en cada test. No hace falta tener MongoDB levantado.

Qué se prueba:

- El endpoint raíz.
- Crear un estudiante y recuperarlo por su `id`.
- Listar estudiantes (vacío y con varios).
- Eliminar un estudiante y comprobar que después da 404.
- 404 al consultar o eliminar un `id` que no existe.
- 422 con datos no válidos (nombre o email demasiado cortos, edad negativa o no numérica) y cuando falta algún campo obligatorio.

```bash
pip install -r requirements.txt
pytest
```

## Tareas realizas por cada componente del grupo

### Ignacio

- Crear el repositorio, configuración inicial del repositorio
- Crear organización y permisos a los compentes 
- Crear el código de la aplicación
- Crear la rama feature/logic y generar pull resquest inicial
- Revisión PRs
- Documentación

### Moisés

- Revisar código de rama feature/logic realizar cambios en la rama para crear .gitignore , borrado de caches y algunos ajustes en fichero de dependencias
- Creación del fichero README.md
- Creación de rama feature/ci-integracion con el fichero de pipeline de integración: se ejecutan los tests y comprueba la construcción de la rama Docker
- Realiza nueva rama feature/cambio1-codigo con nuevo endpoint put para probar el pipeline

### Álvaro
- Creación de la rama feature/cd-integracion con el fichero de pipeline de construcción: se lanza al hacer push a main.
- Creación del repositorio en [Dockerhub]{https://hub.docker.com/r/donettello/practica_devops_grupo3}.
- Creación de variables de entorno para Dockerhub.

### Raúl
- Creación de la rama feature/cd-deploy con el fichero de despliegue: se lanza de manera manual desde actions 
- Despliega la imagen de Docker Hub en Azure Container Apps.