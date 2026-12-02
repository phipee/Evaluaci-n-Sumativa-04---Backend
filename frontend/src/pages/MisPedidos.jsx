import { useCallback, useEffect, useState } from 'react'

import api from '../api/axios.js'
import { formatearPesos } from '../utils/format.js'

function getResults(data) {
  return Array.isArray(data) ? data : data?.results || []
}

function getErrorMessage(error) {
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

function fechaLegible(fecha) {
  return new Intl.DateTimeFormat('es-CL', {
    dateStyle: 'medium',
    timeStyle: 'short',
  }).format(new Date(fecha))
}

export default function MisPedidos() {
  const [pedidos, setPedidos] = useState([])
  const [cargando, setCargando] = useState(true)
  const [errorCarga, setErrorCarga] = useState('')
  const [notificacion, setNotificacion] = useState(null)
  const [cancelando, setCancelando] = useState(null)
  const [pagina, setPagina] = useState(null)

  const cargarPedidos = useCallback(async (page = 1, signal) => {
    try {
      const { data } = await api.get('/pedidos/', {
        params: { page },
        signal,
      })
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
    } catch (error) {
      if (signal?.aborted) return
      setPedidos([])
      setPagina(null)
      setErrorCarga(getErrorMessage(error))
    } finally {
      if (!signal?.aborted) setCargando(false)
    }
  }, [])

  useEffect(() => {
    const controller = new AbortController()
    void Promise.resolve().then(() => cargarPedidos(1, controller.signal))
    return () => controller.abort()
  }, [cargarPedidos])

  const cancelarPedido = async (pedido) => {
    const confirmado = window.confirm(
      `¿Quieres cancelar el pedido #${pedido.id}? Esta acción no se puede deshacer.`,
    )
    if (!confirmado) return

    setCancelando(pedido.id)
    setNotificacion(null)
    try {
      await api.post(`/pedidos/${pedido.id}/cancelar/`)
      setNotificacion({
        tipo: 'success',
        texto: `El pedido #${pedido.id} fue cancelado.`,
      })
      await cargarPedidos(pagina?.current || 1)
    } catch (error) {
      setNotificacion({ tipo: 'error', texto: getErrorMessage(error) })
    } finally {
      setCancelando(null)
    }
  }

  return (
    <section className="customer-page">
      <header className="customer-page__heading">
        <div>
          <p className="eyebrow">Tu historial</p>
          <h1>Mis pedidos</h1>
          <p>Sigue cada preparación desde que la confirmas hasta que la disfrutas.</p>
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
          Cargando tus pedidos...
        </div>
      ) : pedidos.length === 0 ? (
        <div className="empty-state">
          <h2>Aún no tienes pedidos</h2>
          <p>Cuando confirmes tu primera compra, aparecerá aquí.</p>
        </div>
      ) : (
        <div className="orders-list">
          {pedidos.map((pedido) => (
            <article className="order-card" key={pedido.id}>
              <header className="order-card__header">
                <div>
                  <p className="eyebrow">Pedido #{pedido.id}</p>
                  <h2>{fechaLegible(pedido.fecha_creacion)}</h2>
                </div>
                <span
                  className={`order-status order-status--${pedido.estado
                    .toLowerCase()
                    .replaceAll(' ', '-')}`}
                >
                  {pedido.estado}
                </span>
              </header>
              <div className="order-card__pickup">
                <span>Hora de retiro</span>
                <strong>{pedido.hora_retiro?.slice(0, 5)}</strong>
              </div>
              <ul className="order-details">
                {(pedido.detalles || []).map((detalle) => (
                  <li key={detalle.id}>
                    <span>
                      {detalle.cantidad} × {detalle.producto_nombre}
                      <small>{detalle.producto_codigo}</small>
                    </span>
                    <strong>
                      {formatearPesos(detalle.cantidad * detalle.precio_unitario)}
                    </strong>
                  </li>
                ))}
              </ul>
              {pedido.observacion && (
                <p className="order-card__note">
                  <strong>Observación:</strong> {pedido.observacion}
                </p>
              )}
              <footer className="order-card__footer">
                <span>Total</span>
                <strong>{formatearPesos(pedido.total)}</strong>
                {pedido.estado === 'Pendiente' && (
                  <button
                    className="button button--outline button--danger"
                    disabled={cancelando === pedido.id}
                    onClick={() => cancelarPedido(pedido)}
                    type="button"
                  >
                    {cancelando === pedido.id
                      ? 'Cancelando...'
                      : 'Cancelar Pedido'}
                  </button>
                )}
              </footer>
            </article>
          ))}
        </div>
      )}

      {!cargando && pagina && (pagina.previous || pagina.next) && (
        <nav className="pagination" aria-label="Paginación de mis pedidos">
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
