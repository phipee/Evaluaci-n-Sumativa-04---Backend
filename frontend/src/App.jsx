import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom'

import { AuthProvider } from './context/AuthContext.jsx'
import Navbar from './components/Navbar.jsx'
import ProtectedRoute from './components/ProtectedRoute.jsx'
import { useAuth } from './context/useAuth.js'
import { getHomeRoute } from './utils/roleNavigation.js'
import Login from './pages/Login.jsx'
import Catalogo from './pages/Catalogo.jsx'
import MisPedidos from './pages/MisPedidos.jsx'
import AdminProductos from './pages/AdminProductos.jsx'
import AdminPedidos from './pages/AdminPedidos.jsx'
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

function HomeRedirect() {
  const { usuario, cargando } = useAuth()

  if (cargando) {
    return (
      <div className="loading-screen" role="status">
        Verificando sesión...
      </div>
    )
  }

  const destination = usuario ? getHomeRoute(usuario.rol) : '/login'
  return <Navigate to={destination} replace />
}

function AppRoutes() {
  return (
    <Routes>
      <Route path="/login" element={<Login />} />
      <Route
        path="/catalogo"
        element={
          <ProtectedPage rolRequerido={['cliente', 'barista']}>
            <Catalogo />
          </ProtectedPage>
        }
      />
      <Route
        path="/mis-pedidos"
        element={
          <ProtectedPage rolRequerido="cliente">
            <MisPedidos />
          </ProtectedPage>
        }
      />
      <Route
        path="/admin/productos"
        element={
          <ProtectedPage rolRequerido="encargado">
            <AdminProductos />
          </ProtectedPage>
        }
      />
      <Route
        path="/admin/pedidos"
        element={
          <ProtectedPage rolRequerido={['encargado', 'barista']}>
            <AdminPedidos />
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
