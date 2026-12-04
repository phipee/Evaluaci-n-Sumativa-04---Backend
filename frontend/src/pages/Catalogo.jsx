import { useCallback, useEffect, useMemo, useState } from 'react'

import api from '../api/axios.js'
import { useAuth } from '../context/useAuth.js'
import { formatearPesos } from '../utils/format.js'

function getResults(data) {
  return Array.isArray(data) ? data : data?.results || []
}

function getErrorMessage(error) {
  const data = error.response?.data
  if (!data) {
    return 'No se pudo conectar con el servidor. Inténtalo nuevamente.'
  }

  const messages = []
  const collect = (value) => {
    if (typeof value === 'string') {
      messages.push(value)
    } else if (Array.isArray(value)) {
      value.forEach(collect)
    } else if (value && typeof value === 'object') {
      Object.entries(value).forEach(([key, nested]) => {
        if (key !== 'detail') messages.push(`${key}:`)
        collect(nested)
      })
    }
  }
  collect(data)
  return messages.join(' ') || 'No se pudo completar el pedido.'
}

export default function Catalogo() {
  const { usuario } = useAuth()
  const esCliente = usuario?.rol === 'cliente'
  const [categorias, setCategorias] = useState([])
  const [productos, setProductos] = useState([])
  const [pagina, setPagina] = useState(null)
  const [cargando, setCargando] = useState(true)
  const [errorCarga, setErrorCarga] = useState('')
  const [busqueda, setBusqueda] = useState('')
  const [termino, setTermino] = useState('')
  const [categoriaSeleccionada, setCategoriaSeleccionada] = useState('')
  const [carrito, setCarrito] = useState([])
  const [horaRetiro, setHoraRetiro] = useState('')
  const [observacion, setObservacion] = useState('')
  const [enviando, setEnviando] = useState(false)
  const [mensaje, setMensaje] = useState(null)

  const cargarCatalogo = useCallback(async (page = 1, signal) => {
    try {
      const params = { page }
      if (termino) params.search = termino
      if (categoriaSeleccionada) params.categoria = categoriaSeleccionada

      const [categoriasResponse, productosResponse] = await Promise.all([
        api.get('/categorias/', { signal }),
        api.get('/productos/', { params, signal }),
      ])
      setCategorias(getResults(categoriasResponse.data))
      setProductos(getResults(productosResponse.data))
      setPagina(
        Array.isArray(productosResponse.data)
          ? null
          : {
              count: productosResponse.data.count,
              next: productosResponse.data.next,
              previous: productosResponse.data.previous,
              current: page,
            },
      )
    } catch (error) {
      if (signal?.aborted) return
      setProductos([])
      setPagina(null)
      setErrorCarga(getErrorMessage(error))
    } finally {
      if (!signal?.aborted) setCargando(false)
    }
  }, [categoriaSeleccionada, termino])

  useEffect(() => {
    const controller = new AbortController()
    void Promise.resolve().then(() => cargarCatalogo(1, controller.signal))
    return () => controller.abort()
  }, [cargarCatalogo])

  const unidadesTotales = useMemo(
    () => carrito.reduce((total, item) => total + item.cantidad, 0),
    [carrito],
  )

  const actualizarCantidad = (producto, delta) => {
    setMensaje(null)
    setCarrito((actual) => {
      const existente = actual.find((item) => item.id === producto.id)
      const cantidadActual = existente?.cantidad || 0
      const nuevaCantidad = cantidadActual + delta
      const unidadesActuales = actual.reduce(
        (total, item) => total + item.cantidad,
        0,
      )

      if (
        nuevaCantidad < 0 ||
        nuevaCantidad > producto.stock ||
        unidadesActuales + delta > 10
      ) {
        return actual
      }

      if (nuevaCantidad === 0) {
        return actual.filter((item) => item.id !== producto.id)
      }
      if (existente) {
        return actual.map((item) =>
          item.id === producto.id ? { ...item, cantidad: nuevaCantidad } : item,
        )
      }
      return [...actual, { ...producto, cantidad: nuevaCantidad }]
    })
  }

  const quitarDelCarrito = (productoId) => {
    setCarrito((actual) => actual.filter((item) => item.id !== productoId))
  }

  const totalCarrito = carrito.reduce(
    (total, item) => total + item.precio * item.cantidad,
    0,
  )

  const buscar = (event) => {
    event.preventDefault()
    setCargando(true)
    setErrorCarga('')
    const nuevoTermino = busqueda.trim()
    if (nuevoTermino === termino) {
      cargarCatalogo(1)
    } else {
      setTermino(nuevoTermino)
    }
  }

  const confirmarPedido = async (event) => {
    event.preventDefault()
    setMensaje(null)
    setEnviando(true)
    try {
      await api.post('/pedidos/', {
        hora_retiro: horaRetiro,
        observacion,
        items: carrito.map(({ id, cantidad }) => ({
          producto_id: id,
          cantidad,
        })),
      })
      setCarrito([])
      setHoraRetiro('')
      setObservacion('')
      setMensaje({
        tipo: 'success',
        texto: '¡Pedido confirmado! Puedes revisar su estado en Mis Pedidos.',
      })
      setCargando(true)
      setErrorCarga('')
      await cargarCatalogo(pagina?.current || 1)
    } catch (error) {
      setMensaje({ tipo: 'error', texto: getErrorMessage(error) })
    } finally {
      setEnviando(false)
    }
  }

  return (
    <section className="customer-page">
      <header className="customer-page__heading">
        <div>
          <p className="eyebrow">
            {esCliente ? 'Preparado para ti' : 'Consulta de productos'}
          </p>
          <h1>{esCliente ? 'Un antojo, a tu manera.' : 'Catálogo'}</h1>
          <p>
            {esCliente
              ? 'Explora el menú y arma tu próximo momento Fiores.'
              : 'Consulta los productos y su disponibilidad.'}
          </p>
        </div>
        {esCliente && (
          <a className="cart-counter" href="#carrito">
            <span aria-hidden="true">▣</span>
            Carrito <strong>{unidadesTotales}</strong>
          </a>
        )}
      </header>

      <div
        className={
          esCliente
            ? 'catalog-layout'
            : 'catalog-layout catalog-layout--read-only'
        }
      >
        <div className="catalog-main">
          <form className="catalog-filters" onSubmit={buscar}>
            <label className="visually-hidden" htmlFor="buscar-producto">
              Buscar por nombre o código
            </label>
            <input
              id="buscar-producto"
              onChange={(event) => setBusqueda(event.target.value)}
              placeholder="Buscar por nombre o código..."
              value={busqueda}
            />
            <label className="visually-hidden" htmlFor="filtrar-categoria">
              Filtrar por categoría
            </label>
            <select
              id="filtrar-categoria"
              onChange={(event) => {
                setCargando(true)
                setErrorCarga('')
                setCategoriaSeleccionada(event.target.value)
              }}
              value={categoriaSeleccionada}
            >
              <option value="">Todas las categorías</option>
              {categorias.map((categoria) => (
                <option key={categoria.id} value={categoria.id}>
                  {categoria.nombre}
                </option>
              ))}
            </select>
            <button className="button button--primary" type="submit">
              Buscar
            </button>
          </form>

          {errorCarga && (
            <div className="notice notice--error" role="alert">
              {errorCarga}{' '}
              <button
                className="text-button"
                onClick={() => {
                  setCargando(true)
                  setErrorCarga('')
                  cargarCatalogo(pagina?.current || 1)
                }}
                type="button"
              >
                Reintentar
              </button>
            </div>
          )}

          {cargando ? (
            <div className="empty-state" role="status">
              Cargando catálogo...
            </div>
          ) : productos.length === 0 ? (
            <div className="empty-state">
              No encontramos productos para esos filtros.
            </div>
          ) : (
            <div className="product-grid">
              {productos.map((producto) => {
                const agotado = producto.stock === 0
                const noDisponible = !producto.disponible
                const enCarrito =
                  carrito.find((item) => item.id === producto.id)?.cantidad || 0
                const puedeAgregar =
                  !agotado &&
                  !noDisponible &&
                  enCarrito < producto.stock &&
                  unidadesTotales < 10

                return (
                  <article className="product-card" key={producto.id}>
                    <div className="product-card__topline">
                      <span className="product-card__code">{producto.codigo}</span>
                      {(agotado || noDisponible) && (
                        <span className="product-card__status">
                          {agotado ? 'Agotado' : 'No disponible'}
                        </span>
                      )}
                    </div>
                    <div className="product-card__art" aria-hidden="true">
                      <span>F</span>
                    </div>
                    <p className="product-card__category">
                      {producto.categoria_nombre}
                    </p>
                    <h2>{producto.nombre}</h2>
                    <div className="product-card__footer">
                      <strong>{formatearPesos(producto.precio)}</strong>
                      {esCliente && (
                        <button
                          aria-label={`Agregar ${producto.nombre} al carrito`}
                          className="button button--primary"
                          disabled={!puedeAgregar}
                          onClick={() => actualizarCantidad(producto, 1)}
                          type="button"
                        >
                          Agregar
                        </button>
                      )}
                    </div>
                  </article>
                )
              })}
            </div>
          )}

          {pagina && (pagina.previous || pagina.next) && (
            <nav className="pagination" aria-label="Paginación del catálogo">
              <button
                className="button button--outline"
                disabled={!pagina.previous || cargando}
                onClick={() => {
                  setCargando(true)
                  cargarCatalogo(pagina.current - 1)
                }}
                type="button"
              >
                Anterior
              </button>
              <span>{pagina.count} productos</span>
              <button
                className="button button--outline"
                disabled={!pagina.next || cargando}
                onClick={() => {
                  setCargando(true)
                  cargarCatalogo(pagina.current + 1)
                }}
                type="button"
              >
                Siguiente
              </button>
            </nav>
          )}
        </div>

        {esCliente && (
          <aside className="cart-panel" id="carrito">
          <div className="cart-panel__heading">
            <div>
              <p className="eyebrow">Tu selección</p>
              <h2>Tu carrito</h2>
            </div>
            <span className="cart-panel__count">{unidadesTotales}</span>
          </div>

          {carrito.length === 0 ? (
            <p className="cart-empty">Aún no agregas productos.</p>
          ) : (
            <>
              <ul className="cart-items">
                {carrito.map((item) => (
                  <li className="cart-item" key={item.id}>
                    <div className="cart-item__details">
                      <strong>{item.nombre}</strong>
                      <span>{formatearPesos(item.precio * item.cantidad)}</span>
                    </div>
                    <div className="quantity-control">
                      <button
                        aria-label={`Restar ${item.nombre}`}
                        onClick={() => actualizarCantidad(item, -1)}
                        type="button"
                      >
                        −
                      </button>
                      <span>{item.cantidad}</span>
                      <button
                        aria-label={`Sumar ${item.nombre}`}
                        disabled={
                          item.cantidad >= item.stock || unidadesTotales >= 10
                        }
                        onClick={() => actualizarCantidad(item, 1)}
                        type="button"
                      >
                        +
                      </button>
                      <button
                        aria-label={`Quitar ${item.nombre} del carrito`}
                        className="quantity-control__remove"
                        onClick={() => quitarDelCarrito(item.id)}
                        type="button"
                      >
                        Quitar
                      </button>
                    </div>
                  </li>
                ))}
              </ul>

              <div className="cart-total">
                <span>Total</span>
                <strong>{formatearPesos(totalCarrito)}</strong>
              </div>

              <form className="order-form" onSubmit={confirmarPedido}>
                <label htmlFor="hora-retiro">Hora de retiro</label>
                <input
                  id="hora-retiro"
                  onChange={(event) => setHoraRetiro(event.target.value)}
                  required
                  type="time"
                  value={horaRetiro}
                />
                <label htmlFor="observacion">Observación (opcional)</label>
                <textarea
                  id="observacion"
                  onChange={(event) => setObservacion(event.target.value)}
                  placeholder="¿Alguna indicación para tu pedido?"
                  rows="3"
                  value={observacion}
                />
                {mensaje && (
                  <p
                    className={`notice notice--${mensaje.tipo}`}
                    role={mensaje.tipo === 'error' ? 'alert' : 'status'}
                  >
                    {mensaje.texto}
                  </p>
                )}
                <button
                  className="button button--primary order-form__submit"
                  disabled={enviando || !horaRetiro}
                  type="submit"
                >
                  {enviando ? 'Confirmando...' : 'Confirmar Pedido'}
                </button>
              </form>
            </>
          )}
          {carrito.length === 0 && mensaje && (
            <p
              className={`notice notice--${mensaje.tipo}`}
              role={mensaje.tipo === 'error' ? 'alert' : 'status'}
            >
              {mensaje.texto}
            </p>
          )}
          </aside>
        )}
      </div>
    </section>
  )
}
