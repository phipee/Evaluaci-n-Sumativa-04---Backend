import { useState } from 'react'
import { Navigate, useLocation, useNavigate } from 'react-router-dom'

import { useAuth } from '../context/useAuth.js'

export default function Login() {
  const { usuario, cargando: cargandoSesion, errorInicial, login } = useAuth()
  const navigate = useNavigate()
  const location = useLocation()
  const [username, setUsername] = useState('')
  const [password, setPassword] = useState('')
  const [enviando, setEnviando] = useState(false)
  const [error, setError] = useState('')

  if (cargandoSesion) {
    return (
      <div className="loading-screen" role="status">
        Verificando sesión...
      </div>
    )
  }

  if (usuario) {
    const home = usuario.rol === 'encargado' ? '/admin/productos' : '/catalogo'
    return <Navigate to={home} replace />
  }

  const handleSubmit = async (event) => {
    event.preventDefault()
    setError('')
    setEnviando(true)

    try {
      const profile = await login(username.trim(), password)
      const fallback =
        profile.rol === 'encargado' ? '/admin/productos' : '/catalogo'
      navigate(location.state?.from?.pathname || fallback, { replace: true })
    } catch (loginError) {
      if (loginError.response?.status === 401) {
        setError('El usuario o la contraseña son incorrectos.')
      } else if (!loginError.response) {
        setError('No se pudo conectar con el servidor. Inténtalo nuevamente.')
      } else {
        setError(
          loginError.response.data?.detail ||
            'No se pudo iniciar sesión. Inténtalo nuevamente.',
        )
      }
    } finally {
      setEnviando(false)
    }
  }

  return (
    <main className="login-page">
      <section className="login-card" aria-labelledby="login-title">
        <div className="login-card__illustration" aria-hidden="true">
          <span className="coffee-bean coffee-bean--one" />
          <span className="coffee-bean coffee-bean--two" />
          <span className="coffee-cup">
            <span className="coffee-cup__steam" />
            <span className="coffee-cup__body" />
          </span>
        </div>

        <div className="login-card__heading">
          <p className="eyebrow">Bienvenido a Cafetería Fiores</p>
          <h1 id="login-title">Tu pausa favorita empieza aquí.</h1>
          <p>Inicia sesión para continuar.</p>
        </div>

        <form className="login-form" onSubmit={handleSubmit}>
          <label htmlFor="username">Usuario</label>
          <input
            autoComplete="username"
            autoFocus
            id="username"
            name="username"
            onChange={(event) => setUsername(event.target.value)}
            placeholder="Ingresa tu usuario"
            required
            value={username}
          />

          <label htmlFor="password">Contraseña</label>
          <input
            autoComplete="current-password"
            id="password"
            name="password"
            onChange={(event) => setPassword(event.target.value)}
            placeholder="Ingresa tu contraseña"
            required
            type="password"
            value={password}
          />

          {(error || errorInicial) && (
            <p className="form-error" role="alert">
              {error || errorInicial}
            </p>
          )}

          <button
            className="button button--primary login-form__submit"
            disabled={enviando}
            type="submit"
          >
            {enviando ? 'Iniciando sesión...' : 'Iniciar sesión'}
          </button>
        </form>

        <p className="login-card__footer">Hecho con cariño y buen café.</p>
      </section>
    </main>
  )
}
