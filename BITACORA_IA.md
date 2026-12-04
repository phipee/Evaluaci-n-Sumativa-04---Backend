los errores encontrados por la ia estann en los prompts:
2 - 15 - 21 - 24 - 27

Los prompts estan separados según que etapa / commit se hizo
-------------------------------------------
commit 1
1.- sube un commit al link https://github.com/phipee/Evaluaci-n-Sumativa-04---Backend.git pide los permisos que
 quieras el commit debe llamarse "Commit 1 .- creación de la estructura"

commit 2

2.- En backend/config/settings.py, registra rest_framework, corsheaders, django_filters y la app api en INSTALLED_APPS.
ACA LA IA TUVO UN EROR -  por alguna razon la ia elimino los include que importe en los urls.py asi que los tuve que volver a colocar manualmente

3.- Agrega corsheaders.middleware.CorsMiddleware al inicio de MIDDLEWARE (justo debajo de SecurityMiddleware) y whitenoise.middleware.WhiteNoiseMiddleware para archivos estáticos en producción.

4.- Usa python-dotenv y dj-database-url para leer desde backend/.env las siguientes variables: SECRET_KEY, DEBUG (booleano), ALLOWED_HOSTS (lista separada por comas), CORS_ALLOWED_ORIGINS (lista separada por comas) y DATABASE_URL (usando sqlite:///db.sqlite3 como valor por defecto).

5.- Configura REST_FRAMEWORK con paginación global (rest_framework.pagination.PageNumberPagination con PAGE_SIZE = 10) y los filtros DjangoFilterBackend y SearchFilter.

6.- Crea un archivo backend/.env con valores de desarrollo local (DEBUG=True, ALLOWED_HOSTS=localhost,127.0.0.1, CORS_ALLOWED_ORIGINS=http://localhost:5173) y un archivo backend/.env.example con las mismas variables pero sin valores reales.

7.- En backend/config/urls.py, incluye las rutas de api.urls bajo el prefijo api/ y crea el archivo backend/api/urls.py vacío con urlpatterns = []

commit 3
"Crea los modelos de datos en backend/api/models.py y un comando de carga de datos de prueba para 'Cafetería Fiores'
8.- Modelo de usuario personalizado Usuario (heredando de AbstractUser) con un campo rol con opciones 'cliente' y 'encargado' (por defecto 'cliente'). Configura AUTH_USER_MODEL = 'api.Usuario' en backend/config/settings.py y regístralo en backend/api/admin.py

9.- Modelo Categoria: nombre (CharField único) y descripcion (TextField opcional)

10.- Modelo Producto: codigo (CharField único, ej. CAF-001), nombre (CharField), precio (PositiveIntegerField), stock (PositiveIntegerField), disponible (BooleanField default=True) y categoria (ForeignKey a Categoria con on_delete=models.PROTECT y related_name='productos')

11.- Modelo Pedido: cliente (ForeignKey a Usuario con on_delete=models.PROTECT), fecha_creacion (DateTimeField auto_now_add=True), hora_retiro (TimeField), observacion (TextField blank=True, null=True), estado (CharField con opciones: 'Pendiente', 'En preparación', 'Listo', 'Entregado', 'Cancelado', default 'Pendiente'), y total (PositiveIntegerField default=0)

12.- Modelo DetallePedido: pedido (ForeignKey a Pedido con on_delete=models.CASCADE y related_name='detalles'), producto (ForeignKey a Producto con on_delete=models.PROTECT), cantidad (PositiveIntegerField) y precio_unitario (PositiveIntegerField)

13-. Crea el comando personalizado backend/api/management/commands/cargar_datos.py (con sus respectivos __init__.py) que sea idempotente (get_or_create) y cree: 1 usuario encargado (encargado1), 2 usuarios cliente (cliente1, cliente2) con contraseñas conocidas, 4 categorías y 20 productos con códigos CAF-001 a CAF-020, precios entre 1000 y 15000, incluyendo al menos 2 productos con stock=0 y al menos 2 productos con disponible=False

Commit 4

14.-  Configura REST_FRAMEWORK para usar 'rest_framework_simplejwt.authentication.JWTAuthentication' en DEFAULT_AUTHENTICATION_CLASSES, y 'rest_framework.permissions.IsAuthenticated' en DEFAULT_PERMISSION_CLASSES (así todos los endpoints exigen token válido por defecto y devuelven 401 si no se envía)

15.- Configura SIMPLE_JWT con ACCESS_TOKEN_LIFETIME = timedelta(minutes=30) y REFRESH_TOKEN_LIFETIME = timedelta(days=1)
ACA LA IA TUVO OTRO EROR - en settings.py from datetime import timedelta la ia solo puso from datetime y no importo timedelta (???)

16.- En backend/api/serializers.py, crea UsuarioMeSerializer que serialice id, username, email, first_name, last_name y rol del modelo Usuario

17.- En backend/api/views.py, crea la vista MeView (usando APIView o RetrieveAPIView) que responda a GET devolviendo los datos del usuario autenticado (request.user) con UsuarioMeSerializer -- luego en backend/api/urls.py (que ya está bajo /api/), registra exactamente estas tres rutas:
- auth/login/ usando TokenObtainPairView (con permission_classes = [AllowAny], aunque TokenObtainPairView ya lo trae).
- auth/refresh/ usando TokenRefreshView.
- me/ usando MeView."

Commit 5

18.- Permisos personalizados (backend/api/permissions.py): crea EsEncargadoOLectura para que cualquier usuario autenticado pueda hacer GET, HEAD, OPTIONS, pero solo los usuarios con user.rol == 'encargado' puedan ejecutar POST, PUT, PATCH, DELETE (si un cliente lo intenta, debe devolver 403 Forbidden)

19.- Serializers (backend/api/serializers.py):
- CategoriaSerializer para todos sus campos.
- ProductoSerializer (incluyendo también categoria_nombre de solo lectura para facilitar el frontend) con validaciones por campo:
- codigo: debe cumplir estrictamente el formato regex ^CAF-\d{3}$ (ej. CAF-001). Si no cumple, lanzar ValidationError en el campo codigo.
- precio: debe estar entre 100 y 20000 (inclusive). Si no cumple, lanzar ValidationError en el campo precio.
- stock: debe ser mayor o igual a 0 (>= 0). Si no cumple, lanzar ValidationError en el campo stock.

20.- ViewSets (backend/api/views.py):
- CategoriaViewSet y ProductoViewSet usando ModelViewSet y el permiso EsEncargadoOLectura.
- En ProductoViewSet, habilita búsqueda por nombre y codigo (search_fields = ['nombre', 'codigo']) y filtros exactos por categoria y disponible (filterset_fields = ['categoria', 'disponible']).
- Protección al eliminar (método destroy en ambos ViewSets): envuelve el borrado en un try...except ProtectedError (de django.db.models.deletion). Si se intenta eliminar una categoría que tiene productos o un producto que figura en algún DetallePedido, captura ProtectedError y retorna Response({'detail': 'No se puede eliminar porque tiene registros asociados.'}, status=status.HTTP_409_CONFLICT).

21.- Rutas (backend/api/urls.py): registra categorias y productos usando DefaultRouter junto a las rutas auth/login/, auth/refresh/ y me/ ya existentes.
ACA LA IA TUVO OTRO EROR - en el urls.py borro todo lo que hizo anteriormente la ia y hizo que se dejaran de linkear entre si asi q lo corregi yo


commit 6
Implementa el endpoint /api/pedidos/ y sus acciones personalizadas en backend/api/
22. Serializers (backend/api/serializers.py):
- DetallePedidoSerializer: muestra id, producto (id), producto_nombre (solo lectura), producto_codigo (solo lectura), cantidad y precio_unitario.
- PedidoSerializer: muestra id, cliente, cliente_username (solo lectura), fecha_creacion, hora_retiro, observacion, estado, total y detalles (anidado con DetallePedidoSerializer en modo lectura).
- CrearPedidoSerializer: recibe hora_retiro (TimeField), observacion (opcional) y items (lista de objetos con producto_id y cantidad).

23. Visibilidad y acceso (get_queryset en PedidoViewSet):
- Si request.user.rol == 'cliente', filtrar estrictamente Pedido.objects.filter(cliente=request.user).order_by('-fecha_creacion'). Así, si un cliente intenta consultar o actuar sobre un pedido ajeno por ID, DRF responderá automáticamente 404 Not Found.
- Si request.user.rol == 'encargado', filtrar los pedidos creados en el día actual (fecha_creacion__date=timezone.localdate()) ordenados por hora_retiro o -fecha_creacion, permitiendo filtrar por el query param ?estado=.

24. Creación de pedido (POST /api/pedidos/):
- Solo usuarios con rol == 'cliente' pueden crear pedidos (si un encargado intenta crear, devolver 403 Forbidden).
- Ejecutar toda la creación dentro de with transaction.atomic(): usando select_for_update() sobre los productos para garantizar operación todo o nada:
- Validar que items no esté vacío.
- Validar que hora_retiro esté entre 08:00 y 18:00 (inclusive).
- Validar que hora_retiro tenga al menos 20 minutos de anticipación respecto a la hora local actual (timezone.localtime()). Si es menor a 20 minutos o ya pasó, lanzar ValidationError en el campo hora_retiro.
- Validar que la cantidad máxima sea 10 unidades (valida tanto que cada item tenga entre 1 y 10 unidades como que el total de unidades del pedido no supere 10, lanzando error claro en JSON).
- Para cada item: verificar que el producto exista, tenga disponible=True y stock >= cantidad. Si alguno falla, hacer rollback y devolver error JSON.
- Crear el Pedido, crear cada DetallePedido congelando el precio_unitario actual del producto, descontar el stock de cada producto, calcular el total del pedido y guardarlo. Retornar HTTP 201 Created con PedidoSerializer.
ACA LA IA TUVO OTRO EROR - los puntos sobre hora_retiro no los hacia y daba error, al final lo corregi con gemini haciendo lo que indicaba gemini

25. Cancelar pedido (POST /api/pedidos/{id}/cancelar/):
- Solo el cliente dueño puede cancelar, y únicamente si pedido.estado == 'Pendiente' (si está en otro estado, devolver 400 Bad Request con mensaje claro).
 Dentro de transaction.atomic(), cambiar estado = 'Cancelado' y sumar de vuelta detalle.cantidad al stock de cada producto asociado.

26. Avanzar estado (PATCH /api/pedidos/{id}/avanzar-estado/):
- Solo usuarios con rol == 'encargado' pueden ejecutar esta acción (si es cliente, devolver 403 Forbidden).
- Avanzar estrictamente según la secuencia: 'Pendiente' -> 'En preparación' -> 'Listo' -> 'Entregado'. Si el pedido ya está en 'Entregado' o 'Cancelado', devolver 400 Bad Request indicando que no se puede avanzar más.

27. Registra pedidos en el DefaultRouter de backend/api/urls.py."
ACA LA IA TUVO OTRO EROR - en vez de registrar los pedidos en backend/api/urls.py la ia lo hizo en backend/config/urls.py asi que copie y pegue donde tenia que ir pero el codgi funcionaba 

commit 7
28. Cliente Axios (frontend/src/api/axios.js):
- Crea una instancia de Axios usando import.meta.env.VITE_API_URL como baseURL.
- Agrega un interceptor de petición (request) que adjunte automáticamente el access token guardado en localStorage en la cabecera Authorization: Bearer <token>.
- Agrega un interceptor de respuesta (response) que, si recibe un error 401 Unauthorized (y no es la petición de login ni un reintento ya fallido), intente renovar el token llamando a POST /auth/refresh/ con el refresh token guardado, actualice el access token y reintente la petición original. Si la renovación falla, limpia localStorage y redirige a /login


29. Contexto de Autenticación (frontend/src/context/AuthContext.jsx):
- Maneja el estado del usuario (obtenido desde GET /me/), cargando y las funciones login(username, password) (que llama a POST /auth/login/, guarda los tokens y luego consulta GET /me/) y logout()

30. Rutas Protegidas (frontend/src/components/ProtectedRoute.jsx):
- Si no hay sesión activa, redirige a /login.
- Si la ruta exige un rol específico (por ejemplo rolRequerido="encargado") y el usuario conectado tiene otro rol (como cliente), muestra una pantalla o mensaje claro de 'Acceso denegado: no tienes permisos para ver esta sección'

31. Barra de Navegación (frontend/src/components/Navbar.jsx):
- Muestra el título 'Cafetería Fiores', enlaces según el rol (para cliente: Catálogo y Mis Pedidos; para encargado: Gestión de Productos y Pedidos del Día), el nombre del usuario conectado, su rol y un botón para cerrar sesión

32. Pantalla de Inicio de Sesión (frontend/src/pages/Login.jsx):
- Formulario limpio y bien estilizado con usuario y contraseña, estado de carga al enviar y mensaje de error claro en pantalla si las credenciales son incorrectas

33. Configura frontend/src/App.jsx con BrowserRouter, AuthProvider y las rutas /login, /catalogo, /mis-pedidos, /admin/productos y /admin/pedidos (puedes dejar páginas placeholder simples para estas últimas 4 mientras se construyen en el siguiente paso). Agrega estilos CSS limpios y modernos en App.css o index.css."

commit 8
34. Formato de moneda (frontend/src/utils/format.js): crea una función auxiliar formatearPesos(valor) que formatee números en pesos chilenos con separador de miles (ej. $2.500 usando Intl.NumberFormat('es-CL', { style: 'currency', currency: 'CLP' }))

35. Pantalla Catálogo y Carrito (frontend/src/pages/Catalogo.jsx):
- Consume GET /categorias/ y GET /productos/ (soportando paginación si la API devuelve results, búsqueda en tiempo real o al enviar por nombre/código usando ?search=, y filtro por categoría usando ?categoria=).
- Muestra cada producto con su código, nombre, categoría y precio formateado en pesos chilenos ($X.XXX).
- Si un producto tiene stock === 0 o disponible === false, muéstralo visualmente marcado como 'Agotado' o 'No disponible' y oculta/deshabilita el botón de agregar al carrito.
- Carrito de compras en pantalla (o panel lateral/modal): incluye un contador visible de unidades totales en el carrito, permite sumar/restar cantidades (validando no superar el stock ni 10 unidades) y eliminar ítems.
- Formulario de confirmación del pedido dentro del carrito: input tipo time para hora_retiro, campo de texto opcional para observacion y botón 'Confirmar Pedido' que envíe POST /pedidos/ con { hora_retiro, observacion, items: [{ producto_id, cantidad }] }.
- Muestra claramente los estados de carga, mensaje de éxito al crear el pedido (limpiando el carrito y recargando el catálogo para actualizar el stock) y los errores específicos que devuelva la API (como horario fuera de rango o falta de anticipación)

36. Pantalla Mis Pedidos (frontend/src/pages/MisPedidos.jsx):
- Consume GET /pedidos/ mostrando el historial de pedidos del cliente con su fecha, hora de retiro, estado, total formateado en pesos chilenos y el detalle de productos comprados.
- Para los pedidos cuyo estado sea 'Pendiente', muestra un botón 'Cancelar Pedido' (con confirmación) que llame a POST /pedidos/{id}/cancelar/, recargue la lista y muestre notificación de éxito o error

37. Conecta ambas páginas en frontend/src/App.jsx bajo las rutas protegidas /catalogo y /mis-pedidos."

commit 9

37 Gestión de Productos (frontend/src/pages/AdminProductos.jsx)
- Lista todos los productos desde GET /productos/ (soportando paginación con botones Anterior/Siguiente si hay más de 10 resultados, búsqueda y filtro por categoría), mostrando código, nombre, categoría, precio formateado en pesos chilenos, stock y estado disponible.
- Incluye un formulario (modal o sección superior) para Crear (POST /productos/) y Editar (PUT /productos/{id}/) productos, cargando las categorías desde GET /categorias/ en un <select>.
- Manejo de errores de validación por campo: cuando la API responda 400 Bad Request (por ejemplo, código sin formato CAF-000, precio fuera de rango 100-20000 o stock negativo), captura error.response.data y muestra el mensaje de error específico debajo de cada input correspondiente (codigo, nombre, precio, stock, categoria).
- Botón Eliminar (DELETE /productos/{id}/) con cuadro de confirmación (window.confirm o modal). Si la API responde 409 Conflict porque el producto está asociado a un pedido, muestra claramente en pantalla el mensaje de error devuelto por el backend.
- Muestra estados de carga (Cargando...) y mensajes de éxito en cada operación

38 Pedidos del Día (frontend/src/pages/AdminPedidos.jsx)
- Consume GET /pedidos/ (que el backend filtra al día actual para el encargado) e incluye un filtro por estado (Todos, Pendiente, En preparación, Listo, Entregado, Cancelado) usando ?estado=.
- Muestra cada pedido con su número, cliente, hora de retiro, observación, detalle de productos, total en pesos chilenos y una insignia visual con su estado actual.
- Para los pedidos en estado 'Pendiente', 'En preparación' o 'Listo', muestra un botón de acción para avanzar al siguiente estado (PATCH /pedidos/{id}/avanzar-estado/), indicando claramente cuál será el siguiente paso (ej. 'Pasar a En preparación', 'Marcar como Listo', 'Entregar'), con estado de carga y notificación de éxito o error.

39 Conecta ambas páginas en frontend/src/App.jsx bajo las rutas protegidas /admin/productos y /admin/pedidos con rolRequerido="encargado", y asegúrate de que al iniciar sesión como encargado redirija por defecto a /admin/pedidos o /admin/productos."

40.- necesito que al consultar GET /api/me/, debe devolver correctamente el rol barista

41.- en el rol de barista necesito que en el apartado de Pedidos tenga los mismos permisos que el encargado respecto a los pedidos (puede ver los pedidos del día y avanzar su estado de Pendiente / En preparación / Listo / Entregado).

42.- luego el rol de barista necesito que en el apartado de xatálogo no pueda crear, editar ni eliminar categorías o productos (si lo intenta, la API debe responder 403 Forbidden, igual que con un cliente).