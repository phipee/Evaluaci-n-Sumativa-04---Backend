import {
  useCallback,
  useEffect,
  useMemo,
  useState,
} from 'react'

import api from '../api/axios.js'
import AuthContext from './authContext.js'

export function AuthProvider({ children }) {
  const [usuario, setUsuario] = useState(null)
  const [cargando, setCargando] = useState(true)
  const [errorInicial, setErrorInicial] = useState('')

  useEffect(() => {
    let active = true

    const loadUser = async () => {
      if (!localStorage.getItem('access') && !localStorage.getItem('refresh')) {
        setCargando(false)
        return
      }

      try {
        const { data } = await api.get('/me/')
        if (active) {
          setUsuario(data)
        }
      } catch (error) {
        if (active) {
          setUsuario(null)
          setErrorInicial(
            error.response?.status === 401
              ? 'Tu sesión expiró. Inicia sesión nuevamente.'
              : 'No se pudo verificar la sesión. Comprueba la conexión e inténtalo otra vez.',
          )
        }
      } finally {
        if (active) {
          setCargando(false)
        }
      }
    }

    loadUser()
    return () => {
      active = false
    }
  }, [])

  const login = useCallback(async (username, password) => {
    const { data: tokens } = await api.post('/auth/login/', {
      username,
      password,
    })
    if (!tokens.access || !tokens.refresh) {
      throw new Error('El servidor no devolvió los tokens de sesión.')
    }

    localStorage.setItem('access', tokens.access)
    localStorage.setItem('refresh', tokens.refresh)
    setErrorInicial('')

    try {
      const { data: profile } = await api.get('/me/')
      setUsuario(profile)
      return profile
    } catch (error) {
      localStorage.removeItem('access')
      localStorage.removeItem('refresh')
      setUsuario(null)
      throw error
    }
  }, [])

  const logout = useCallback(() => {
    localStorage.removeItem('access')
    localStorage.removeItem('refresh')
    setUsuario(null)
    setErrorInicial('')
  }, [])

  const value = useMemo(
    () => ({ usuario, cargando, errorInicial, login, logout }),
    [usuario, cargando, errorInicial, login, logout],
  )

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>
}
