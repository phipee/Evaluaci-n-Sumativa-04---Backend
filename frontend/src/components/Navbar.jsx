import { NavLink, useNavigate } from 'react-router-dom'

import { useAuth } from '../context/useAuth.js'

export default function Navbar() {
  const { usuario, logout } = useAuth()
  const navigate = useNavigate()
  const isManager = usuario?.rol === 'encargado'
  const isBarista = usuario?.rol === 'barista'
  const links = isManager
    ? [
        { to: '/admin/productos', label: 'Gestión de Productos' },
        { to: '/admin/pedidos', label: 'Pedidos del Día' },
      ]
    : isBarista
        ? [
            { to: '/admin/pedidos', label: 'Pedidos del Día' },
            { to: '/catalogo', label: 'Catálogo' },
          ]
    : [
        { to: '/catalogo', label: 'Catálogo' },
        { to: '/mis-pedidos', label: 'Mis Pedidos' },
      ]
  const roleLabel = isManager ? 'Encargado' : isBarista ? 'Barista' : 'Cliente'

  const handleLogout = () => {
    logout()
    navigate('/login', { replace: true })
  }

  const displayName =
    [usuario?.first_name, usuario?.last_name].filter(Boolean).join(' ') ||
    usuario?.username

  return (
    <header className="navbar">
      <NavLink className="navbar__brand" to="/">
        <span className="navbar__brand-mark" aria-hidden="true">
          F
        </span>
        <span>
          <strong>Cafetería Fiores</strong>
          <small>Un buen momento, taza a taza</small>
        </span>
      </NavLink>

      <nav className="navbar__links" aria-label="Navegación principal">
        {links.map((link) => (
          <NavLink
            key={link.to}
            className={({ isActive }) =>
              isActive ? 'navbar__link navbar__link--active' : 'navbar__link'
            }
            to={link.to}
          >
            {link.label}
          </NavLink>
        ))}
      </nav>

      <div className="navbar__account">
        <div className="navbar__user">
          <span className="navbar__user-name">{displayName}</span>
          <span className="navbar__user-role">{roleLabel}</span>
        </div>
        <button className="button button--outline" onClick={handleLogout}>
          Cerrar sesión
        </button>
      </div>
    </header>
  )
}
