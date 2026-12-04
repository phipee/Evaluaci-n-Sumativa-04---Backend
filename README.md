# Cafetería Fiores
# Esta guia fue hecha con ayuda de github copilot

(PARA QUE EL LOGIN DEL FRONTEND FUNCIONE HAY QUE ABRIR LOS DOS LINKS)

Aplicación full-stack para la gestión de productos y pedidos de Cafetería Fiores.

- Repositorio: [phipee/Evaluaci-n-Sumativa-04---Backend](https://github.com/phipee/Evaluaci-n-Sumativa-04---Backend)
- Backend: Django y Django REST Framework, dentro de `backend/`.
- Frontend: React y Vite, dentro de `frontend/`.
- Dependencias de Python: [`requirements.txt`](./requirements.txt), en la raíz.
- La bitácora de prompts y trabajo se encuentra en [`BITACORA_IA.md`](./BITACORA_IA.md).
- Los datos de prueba se generan mediante el comando Django `cargar_datos`; no se necesita compartir una base de datos local.

## URLs publicadas

- Backend/API: https://evaluaci-n-sumativa-04-backend.onrender.com/
- Frontend: https://evaluaci-n-sumativa-04-backend-1.onrender.com/

## Usuarios de prueba

Usuario: encargado1
Contraseña: FioresEncargado123!

Usuario: cliente1
Contraseña: FioresCliente123!

Usuario: cliente2
Contraseña: FioresCliente123!

Usuario: barista
Contraseña: FioresBarista123!

## Endpoints de la API

Salvo login y renovación, los endpoints requieren autenticación JWT. El listado
global usa paginación de 10 elementos. Los endpoints de escritura de catálogo
requieren el rol `encargado`.

| Método | Endpoint | Acceso y descripción |
| --- | --- | --- |
| `POST` | `/api/auth/login/` | Público; obtiene tokens JWT usando usuario y contraseña. |
| `POST` | `/api/auth/refresh/` | Público; renueva el token de acceso. |
| `GET` | `/api/me/` | Autenticado; devuelve el perfil del usuario actual. |
| `GET` | `/api/categorias/` | Autenticado; lista categorías. |
| `POST` | `/api/categorias/` | Encargado; crea una categoría. |
| `GET` | `/api/categorias/{id}/` | Autenticado; consulta una categoría. |
| `PUT`, `PATCH`, `DELETE` | `/api/categorias/{id}/` | Encargado; modifica o elimina una categoría. |
| `GET` | `/api/productos/` | Autenticado; lista productos. Acepta `page`, `search`, `categoria` y `disponible`. |
| `POST` | `/api/productos/` | Encargado; crea un producto. |
| `GET` | `/api/productos/{id}/` | Autenticado; consulta un producto. |
| `PUT`, `PATCH`, `DELETE` | `/api/productos/{id}/` | Encargado; modifica o elimina un producto. |
| `GET` | `/api/pedidos/` | Cliente: sus pedidos. Encargado: pedidos del día; acepta `estado`. |
| `POST` | `/api/pedidos/` | Cliente; crea un pedido y descuenta stock. |
| `GET` | `/api/pedidos/{id}/` | Autenticado; consulta solo pedidos visibles para su rol. |
| `POST` | `/api/pedidos/{id}/cancelar/` | Cliente dueño; cancela un pedido pendiente y repone stock. |
| `PATCH` | `/api/pedidos/{id}/avanzar-estado/` | Encargado; avanza el pedido al siguiente estado. |

La eliminación de una categoría o producto con registros asociados responde
`409 Conflict`.
## Requisitos

- Python 3.10 o superior.
- Node.js compatible con Vite 8 y npm.
- PowerShell en los comandos de ejemplo siguientes.

## Ejecutar localmente

### 1. Preparar el backend

Desde la raíz del repositorio:

```powershell
cd backend
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r ..\requirements.txt
Copy-Item .env.example .env
```

Edita `backend/.env` con valores locales. Genera una `SECRET_KEY` propia; no
copies una clave real en este README ni en el repositorio. Después ejecuta:

```powershell
python manage.py migrate
python manage.py cargar_datos
python manage.py runserver 127.0.0.1:8000
```

`cargar_datos` crea de forma idempotente tres usuarios, cuatro categorías y
veinte productos de prueba.

### 2. Preparar el frontend

En otra terminal, desde la raíz:

```powershell
cd frontend
npm ci
Copy-Item .env.example .env
npm run dev
```

El `.env` del frontend debe apuntar a la URL base de la API Django. Para el
entorno local, usa la URL definida en `frontend/.env.example`.

### Comprobaciones

Desde `backend/`:

```powershell
python manage.py check
python manage.py test
```

Desde `frontend/`:

```powershell
npm run lint
npm run build
```

## Variables de entorno

Los archivos `.env` locales no se deben subir al repositorio. Usa los archivos
`.env.example` como plantilla y configura estos valores en el entorno local o
en el proveedor de despliegue:

| Variable | Servicio | Uso |
| --- | --- | --- |
| `SECRET_KEY` | Backend | Clave privada de Django; generar una distinta por entorno. |
| `DEBUG` | Backend | Booleano de depuración; desactivarlo en producción. |
| `ALLOWED_HOSTS` | Backend | Hosts permitidos por Django, separados por comas. |
| `CORS_ALLOWED_ORIGINS` | Backend | Orígenes completos autorizados para CORS, separados por comas. |
| `DATABASE_URL` | Backend | URL de conexión de la base de datos; si se omite, Django usa `sqlite:///db.sqlite3`. |
| `VITE_API_URL` | Frontend | URL base de la API, incluyendo el prefijo `/api`. |

No uses las credenciales de demostración ni `DEBUG=True` en producción.
