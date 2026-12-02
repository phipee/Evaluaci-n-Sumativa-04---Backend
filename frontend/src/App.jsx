import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom'

import { AuthProvider } from './context/AuthContext.jsx'
import Navbar from './components/Navbar.jsx'
import ProtectedRoute from './components/ProtectedRoute.jsx'
import { useAuth } from './context/useAuth.js'
import Login from './pages/Login.jsx'
import './App.css'

function ProtectedPage({ children, rolRequerido }) {
  return (
    <ProtectedRoute rolRequerido={rolRequerido}>
      <div className="app-shell">
        <Navbar />
        <main className="page-content">{children}</main>
      </div>
    </ProtectedRoute>
  )
}

function PlaceholderPage({ eyebrow, title, description }) {
  return (
    <section className="placeholder-card">
      <div className="placeholder-card__icon" aria-hidden="true">
        <span />
      </div>
      <p className="eyebrow">{eyebrow}</p>
      <h1>{title}</h1>
      <p className="placeholder-card__description">{description}</p>
      <span className="placeholder-card__note">Próximamente</span>
    </section>
  )
}

function HomeRedirect() {
  const { usuario, cargando } = useAuth()

  if (cargando) {
    return (
      <div className="loading-screen" role="status">
        Verificando sesión...
      </div>
    )
  }

  const destination = usuario
    ? usuario.rol === 'encargado'
      ? '/admin/productos'
      : '/catalogo'
    : '/login'
  return <Navigate to={destination} replace />
}

function AppRoutes() {
  return (
    <Routes>
      <Route path="/login" element={<Login />} />
      <Route
        path="/catalogo"
        element={
          <ProtectedPage>
            <PlaceholderPage
              eyebrow="Para disfrutar"
              title="Nuestro catálogo"
              description="Muy pronto podrás descubrir todas las preparaciones de Cafetería Fiores."
            />
          </ProtectedPage>
        }
      />
      <Route
        path="/mis-pedidos"
        element={
          <ProtectedPage>
            <PlaceholderPage
              eyebrow="Tu historial"
              title="Mis pedidos"
              description="Aquí podrás consultar tus pedidos y su estado."
            />
          </ProtectedPage>
        }
      />
      <Route
        path="/admin/productos"
        element={
          <ProtectedPage rolRequerido="encargado">
            <PlaceholderPage
              eyebrow="Administración"
              title="Gestión de Productos"
              description="Administra el catálogo, los precios y la disponibilidad."
            />
          </ProtectedPage>
        }
      />
      <Route
        path="/admin/pedidos"
        element={
          <ProtectedPage rolRequerido="encargado">
            <PlaceholderPage
              eyebrow="Administración"
              title="Pedidos del Día"
              description="Consulta y gestiona los pedidos pendientes de retiro."
            />
          </ProtectedPage>
        }
      />
      <Route path="/" element={<HomeRedirect />} />
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  )
}

export default function App() {
  return (
    <BrowserRouter>
      <AuthProvider>
        <AppRoutes />
      </AuthProvider>
    </BrowserRouter>
  )
}
