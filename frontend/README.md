# Cafetería Fiores

Frontend React con Vite para la aplicación de Cafetería Fiores.

Los clientes pueden buscar y filtrar el catálogo, crear pedidos desde el carrito y
revisar o cancelar pedidos pendientes desde su historial.
El barista puede consultar el catálogo y los pedidos del día, y avanzar sus
estados. No puede crear pedidos ni administrar el catálogo. Los encargados pueden
administrar productos y actualizar los estados de los pedidos del día.

## Configuración

1. Instala las dependencias con `npm install`.
2. Copia `.env.example` a `.env`.
3. Configura `VITE_API_URL` con la URL base de la API Django, por ejemplo:
   `http://127.0.0.1:8000/api`.

Si no defines `VITE_API_URL`, la aplicación usa esa URL local por defecto.

## Desarrollo

- `npm run dev`: inicia el servidor local de Vite.
- `npm run build`: genera la versión de producción en `dist/`.
- `npm run lint`: ejecuta Oxlint.
