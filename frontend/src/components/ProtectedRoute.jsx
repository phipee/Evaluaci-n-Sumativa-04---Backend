import { Link, Navigate, useLocation } from 'react-router-dom'

import { useAuth } from '../context/useAuth.js'

export default function ProtectedRoute({ children, rolRequerido }) {
  const { usuario, cargando } = useAuth()
  const location = useLocation()

  if (cargando) {
    return (
      <div className="loading-screen" role="status">
        Verificando sesión...
      </div>
    )
  }

  if (!usuario) {
    return <Navigate to="/login" replace state={{ from: location }} />
  }

  const rolesRequeridos = Array.isArray(rolRequerido)
    ? rolRequerido
    : [rolRequerido]

  if (rolRequerido && !rolesRequeridos.includes(usuario.rol)) {
    return (
      <main className="access-denied" role="alert">
        <span className="access-denied__code">403</span>
        <h1>Acceso denegado</h1>
        <p>Acceso denegado: no tienes permisos para ver esta sección.</p>
        <Link to="/">Volver al inicio</Link>
      </main>
    )
  }

  return children
}
