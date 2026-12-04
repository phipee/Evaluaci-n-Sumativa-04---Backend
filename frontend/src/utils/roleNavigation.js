export function getHomeRoute(rol) {
  if (rol === 'encargado') {
    return '/admin/productos'
  }
  if (rol === 'barista') {
    return '/admin/pedidos'
  }
  return '/catalogo'
}
