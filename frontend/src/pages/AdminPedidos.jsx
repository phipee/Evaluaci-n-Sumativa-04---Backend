import { useCallback, useEffect, useState } from 'react'

import api from '../api/axios.js'
import { formatearPesos } from '../utils/format.js'

const estados = [
  'Pendiente',
  'En preparación',
  'Listo',
  'Entregado',
  'Cancelado',
]

const siguienteEstado = {
  Pendiente: {
    estado: 'En preparación',
    accion: 'Pasar a En preparación',
  },
  'En preparación': {
    estado: 'Listo',
    accion: 'Marcar como Listo',
  },
  Listo: {
    estado: 'Entregado',
    accion: 'Entregar',
  },
}

function getResults(data) {
  return Array.isArray(data) ? data : data?.results || []
}

function mensajeDeError(error) {
  const data = error.response?.data
  if (typeof data?.detail === 'string') return data.detail
  if (data && typeof data === 'object') {
    return Object.entries(data)
      .map(([field, messages]) =>
        `${field}: ${Array.isArray(messages) ? messages.join(' ') : messages}`,
      )
      .join(' ')
  }
  return 'No se pudo conectar con el servidor. Inténtalo nuevamente.'
}

export default function AdminPedidos() {
  const [pedidos, setPedidos] = useState([])
  const [filtroEstado, setFiltroEstado] = useState('')
  const [pagina, setPagina] = useState(null)
  const [cargando, setCargando] = useState(true)
  const [errorCarga, setErrorCarga] = useState('')
  const [notificacion, setNotificacion] = useState(null)
  const [avanzando, setAvanzando] = useState(null)

  const cargarPedidos = useCallback(async (page = 1, signal) => {
    try {
      const params = { page }
      if (filtroEstado) params.estado = filtroEstado
      const { data } = await api.get('/pedidos/', { params, signal })
      setPedidos(getResults(data))
      setPagina(
        Array.isArray(data)
          ? null
          : {
              count: data.count,
              next: data.next,
              previous: data.previous,
              current: page,
            },
      )
      setErrorCarga('')
    } catch (error) {
      if (signal?.aborted) return
      setPedidos([])
      setPagina(null)
      setErrorCarga(mensajeDeError(error))
    } finally {
      if (!signal?.aborted) setCargando(false)
    }
  }, [filtroEstado])

  useEffect(() => {
    const controller = new AbortController()
    void Promise.resolve().then(() => cargarPedidos(1, controller.signal))
    return () => controller.abort()
  }, [cargarPedidos])

  const avanzarPedido = async (pedido) => {
    const siguiente = siguienteEstado[pedido.estado]
    if (!siguiente) return

    setAvanzando(pedido.id)
    setNotificacion(null)
    try {
      await api.patch(`/pedidos/${pedido.id}/avanzar-estado/`)
      setNotificacion({
        tipo: 'success',
        texto: `Pedido #${pedido.id}: estado actualizado a "${siguiente.estado}".`,
      })
      await cargarPedidos(pagina?.current || 1)
    } catch (error) {
      setNotificacion({
        tipo: 'error',
        texto: mensajeDeError(error),
      })
    } finally {
      setAvanzando(null)
    }
  }

  return (
    <section className="admin-page">
      <header className="customer-page__heading">
        <div>
          <p className="eyebrow">Administración</p>
          <h1>Pedidos del Día</h1>
          <p>Revisa las órdenes de hoy y actualiza su avance.</p>
        </div>
        <div className="admin-state-filter">
          <label htmlFor="filtrar-estado">Filtrar por estado</label>
          <select
            id="filtrar-estado"
            onChange={(event) => {
              setCargando(true)
              setErrorCarga('')
              setNotificacion(null)
              setFiltroEstado(event.target.value)
            }}
            value={filtroEstado}
          >
            <option value="">Todos</option>
            {estados.map((estado) => (
              <option key={estado} value={estado}>
                {estado}
              </option>
            ))}
          </select>
        </div>
      </header>

      {notificacion && (
        <div
          className={`notice notice--${notificacion.tipo}`}
          role={notificacion.tipo === 'error' ? 'alert' : 'status'}
        >
          {notificacion.texto}
        </div>
      )}

      {errorCarga && (
        <div className="notice notice--error" role="alert">
          {errorCarga}{' '}
          <button
            className="text-button"
            onClick={() => {
              setCargando(true)
              setErrorCarga('')
              cargarPedidos(pagina?.current || 1)
            }}
            type="button"
          >
            Reintentar
          </button>
        </div>
      )}

      {cargando ? (
        <div className="empty-state" role="status">
          Cargando pedidos...
        </div>
      ) : pedidos.length === 0 ? (
        <div className="empty-state">
          <h2>No hay pedidos para mostrar</h2>
          <p>
            {filtroEstado
              ? `No hay pedidos con estado "${filtroEstado}" durante el día de hoy.`
              : 'Los pedidos creados hoy aparecerán aquí.'}
          </p>
        </div>
      ) : (
        <div className="admin-orders">
          {pedidos.map((pedido) => {
            const siguiente = siguienteEstado[pedido.estado]
            return (
              <article className="admin-order-card" key={pedido.id}>
                <header className="admin-order-card__header">
                  <div>
                    <p className="eyebrow">Pedido #{pedido.id}</p>
                    <h2>{pedido.cliente_username}</h2>
                  </div>
                  <span
                    className={`order-status order-status--${pedido.estado
                      .toLowerCase()
                      .replaceAll(' ', '-')}`}
                  >
                    {pedido.estado}
                  </span>
                </header>

                <div className="admin-order-card__meta">
                  <div>
                    <span>Hora de retiro</span>
                    <strong>{pedido.hora_retiro?.slice(0, 5)}</strong>
                  </div>
                  <div>
                    <span>Total</span>
                    <strong>{formatearPesos(pedido.total)}</strong>
                  </div>
                </div>

                {pedido.observacion && (
                  <p className="admin-order-card__note">
                    <strong>Observación:</strong> {pedido.observacion}
                  </p>
                )}

                <ul className="order-details admin-order-details">
                  {(pedido.detalles || []).map((detalle) => (
                    <li key={detalle.id}>
                      <span>
                        {detalle.cantidad} × {detalle.producto_nombre}
                        <small>{detalle.producto_codigo}</small>
                      </span>
                      <strong>
                        {formatearPesos(
                          detalle.cantidad * detalle.precio_unitario,
                        )}
                      </strong>
                    </li>
                  ))}
                </ul>

                {siguiente && (
                  <footer className="admin-order-card__footer">
                    <span>Siguiente: {siguiente.estado}</span>
                    <button
                      className="button button--primary"
                      disabled={avanzando === pedido.id}
                      onClick={() => avanzarPedido(pedido)}
                      type="button"
                    >
                      {avanzando === pedido.id
                        ? 'Actualizando...'
                        : siguiente.accion}
                    </button>
                  </footer>
                )}
              </article>
            )
          })}
        </div>
      )}

      {!cargando && pagina && (pagina.previous || pagina.next) && (
        <nav className="pagination" aria-label="Paginación de pedidos">
          <button
            className="button button--outline"
            disabled={!pagina.previous}
            onClick={() => {
              setCargando(true)
              cargarPedidos(pagina.current - 1)
            }}
            type="button"
          >
            Anterior
          </button>
          <span>{pagina.count} pedidos</span>
          <button
            className="button button--outline"
            disabled={!pagina.next}
            onClick={() => {
              setCargando(true)
              cargarPedidos(pagina.current + 1)
            }}
            type="button"
          >
            Siguiente
          </button>
        </nav>
      )}
    </section>
  )
}
