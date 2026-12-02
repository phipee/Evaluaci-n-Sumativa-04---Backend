import { useCallback, useEffect, useState } from 'react'

import api from '../api/axios.js'
import { formatearPesos } from '../utils/format.js'

const camposEditables = [
  'codigo',
  'nombre',
  'precio',
  'stock',
  'disponible',
  'categoria',
]

function getResults(data) {
  return Array.isArray(data) ? data : data?.results || []
}

function errorDeApi(error) {
  const data = error.response?.data
  if (!data) {
    return {
      fields: {},
      message: 'No se pudo conectar con el servidor. Inténtalo nuevamente.',
    }
  }

  const fields = {}
  const globalMessages = []
  for (const [field, value] of Object.entries(data)) {
    const text = Array.isArray(value) ? value.join(' ') : String(value)
    if (camposEditables.includes(field)) {
      fields[field] = text
    } else {
      globalMessages.push(text)
    }
  }
  return {
    fields,
    message: globalMessages.join(' ') || '',
  }
}

function mensajeDeError(error) {
  return errorDeApi(error).message || 'No se pudo completar la operación.'
}

const formularioVacio = {
  codigo: '',
  nombre: '',
  precio: '',
  stock: '',
  disponible: true,
  categoria: '',
}

export default function AdminProductos() {
  const [productos, setProductos] = useState([])
  const [categorias, setCategorias] = useState([])
  const [pagina, setPagina] = useState(null)
  const [cargando, setCargando] = useState(true)
  const [errorCarga, setErrorCarga] = useState('')
  const [busqueda, setBusqueda] = useState('')
  const [termino, setTermino] = useState('')
  const [categoriaFiltro, setCategoriaFiltro] = useState('')
  const [formulario, setFormulario] = useState(null)
  const [formData, setFormData] = useState(formularioVacio)
  const [erroresCampo, setErroresCampo] = useState({})
  const [errorFormulario, setErrorFormulario] = useState('')
  const [guardando, setGuardando] = useState(false)
  const [eliminando, setEliminando] = useState(null)
  const [notificacion, setNotificacion] = useState(null)

  const cargarProductos = useCallback(async (page = 1, signal) => {
    try {
      const params = { page }
      if (termino) params.search = termino
      if (categoriaFiltro) params.categoria = categoriaFiltro

      const [productosResponse, categoriasResponse] = await Promise.all([
        api.get('/productos/', { params, signal }),
        api.get('/categorias/', { signal }),
      ])
      setProductos(getResults(productosResponse.data))
      setCategorias(getResults(categoriasResponse.data))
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
      setErrorCarga('')
    } catch (error) {
      if (signal?.aborted) return
      setProductos([])
      setPagina(null)
      setErrorCarga(mensajeDeError(error))
    } finally {
      if (!signal?.aborted) setCargando(false)
    }
  }, [categoriaFiltro, termino])

  useEffect(() => {
    const controller = new AbortController()
    void Promise.resolve().then(() => cargarProductos(1, controller.signal))
    return () => controller.abort()
  }, [cargarProductos])

  const abrirCrear = () => {
    setFormulario({ tipo: 'crear' })
    setFormData(formularioVacio)
    setErroresCampo({})
    setErrorFormulario('')
    setNotificacion(null)
  }

  const abrirEditar = (producto) => {
    setFormulario({ tipo: 'editar', id: producto.id })
    setFormData({
      codigo: producto.codigo,
      nombre: producto.nombre,
      precio: String(producto.precio),
      stock: String(producto.stock),
      disponible: producto.disponible,
      categoria: String(producto.categoria),
    })
    setErroresCampo({})
    setErrorFormulario('')
    setNotificacion(null)
  }

  const cerrarFormulario = () => {
    if (guardando) return
    setFormulario(null)
    setErroresCampo({})
    setErrorFormulario('')
  }

  const enviarFormulario = async (event) => {
    event.preventDefault()
    setErroresCampo({})
    setErrorFormulario('')
    setNotificacion(null)
    setGuardando(true)
    const payload = {
      ...formData,
      precio: Number(formData.precio),
      stock: Number(formData.stock),
      categoria: Number(formData.categoria),
    }

    try {
      if (formulario.tipo === 'crear') {
        await api.post('/productos/', payload)
        setNotificacion({
          tipo: 'success',
          texto: 'Producto creado correctamente.',
        })
      } else {
        await api.put(`/productos/${formulario.id}/`, payload)
        setNotificacion({
          tipo: 'success',
          texto: 'Producto actualizado correctamente.',
        })
      }
      setFormulario(null)
      await cargarProductos(pagina?.current || 1)
    } catch (error) {
      const resultado = errorDeApi(error)
      setErroresCampo(resultado.fields)
      setErrorFormulario(
        resultado.message ||
          'Revisa los campos indicados y vuelve a intentarlo.',
      )
    } finally {
      setGuardando(false)
    }
  }

  const eliminarProducto = async (producto) => {
    if (
      !window.confirm(
        `¿Eliminar ${producto.nombre} (${producto.codigo})? Esta acción no se puede deshacer.`,
      )
    ) {
      return
    }

    setEliminando(producto.id)
    setNotificacion(null)
    try {
      await api.delete(`/productos/${producto.id}/`)
      setNotificacion({
        tipo: 'success',
        texto: `El producto ${producto.codigo} fue eliminado.`,
      })
      const siguientePagina =
        productos.length === 1 && (pagina?.current || 1) > 1
          ? pagina.current - 1
          : pagina?.current || 1
      setCargando(true)
      await cargarProductos(siguientePagina)
    } catch (error) {
      setNotificacion({
        tipo: 'error',
        texto: mensajeDeError(error),
      })
    } finally {
      setEliminando(null)
    }
  }

  const buscar = (event) => {
    event.preventDefault()
    const nuevoTermino = busqueda.trim()
    setNotificacion(null)
    setErrorCarga('')
    setCargando(true)
    if (nuevoTermino === termino) {
      cargarProductos(1)
    } else {
      setTermino(nuevoTermino)
    }
  }

  const cambiarCampo = (event) => {
    const { name, value, type, checked } = event.target
    setFormData((actual) => ({
      ...actual,
      [name]: type === 'checkbox' ? checked : value,
    }))
    setErroresCampo((actual) => ({ ...actual, [name]: '' }))
  }

  return (
    <section className="admin-page">
      <header className="customer-page__heading">
        <div>
          <p className="eyebrow">Administración</p>
          <h1>Gestión de Productos</h1>
          <p>Administra el catálogo, los precios y la disponibilidad.</p>
        </div>
        <button className="button button--primary" onClick={abrirCrear} type="button">
          Crear producto
        </button>
      </header>

      {notificacion && (
        <div
          className={`notice notice--${notificacion.tipo}`}
          role={notificacion.tipo === 'error' ? 'alert' : 'status'}
        >
          {notificacion.texto}
        </div>
      )}

      {formulario && (
        <section className="admin-form-panel" aria-labelledby="product-form-title">
          <div className="admin-form-panel__heading">
            <div>
              <p className="eyebrow">
                {formulario.tipo === 'crear' ? 'Nuevo registro' : 'Actualizar registro'}
              </p>
              <h2 id="product-form-title">
                {formulario.tipo === 'crear' ? 'Crear producto' : 'Editar producto'}
              </h2>
            </div>
            <button
              aria-label="Cerrar formulario"
              className="button button--outline"
              disabled={guardando}
              onClick={cerrarFormulario}
              type="button"
            >
              Cerrar
            </button>
          </div>

          {errorFormulario && (
            <p className="notice notice--error" role="alert">
              {errorFormulario}
            </p>
          )}

          <form className="admin-product-form" onSubmit={enviarFormulario}>
            <div className="admin-form-field">
              <label htmlFor="producto-codigo">Código</label>
              <input
                autoComplete="off"
                id="producto-codigo"
                maxLength={20}
                name="codigo"
                onChange={cambiarCampo}
                placeholder="CAF-001"
                required
                value={formData.codigo}
              />
              {erroresCampo.codigo && (
                <small className="field-error">{erroresCampo.codigo}</small>
              )}
            </div>
            <div className="admin-form-field">
              <label htmlFor="producto-nombre">Nombre</label>
              <input
                id="producto-nombre"
                maxLength={150}
                name="nombre"
                onChange={cambiarCampo}
                required
                value={formData.nombre}
              />
              {erroresCampo.nombre && (
                <small className="field-error">{erroresCampo.nombre}</small>
              )}
            </div>
            <div className="admin-form-field">
              <label htmlFor="producto-precio">Precio (CLP)</label>
              <input
                id="producto-precio"
                name="precio"
                onChange={cambiarCampo}
                required
                type="number"
                value={formData.precio}
              />
              {erroresCampo.precio && (
                <small className="field-error">{erroresCampo.precio}</small>
              )}
            </div>
            <div className="admin-form-field">
              <label htmlFor="producto-stock">Stock</label>
              <input
                id="producto-stock"
                name="stock"
                onChange={cambiarCampo}
                required
                type="number"
                value={formData.stock}
              />
              {erroresCampo.stock && (
                <small className="field-error">{erroresCampo.stock}</small>
              )}
            </div>
            <div className="admin-form-field">
              <label htmlFor="producto-categoria">Categoría</label>
              <select
                id="producto-categoria"
                name="categoria"
                onChange={cambiarCampo}
                required
                value={formData.categoria}
              >
                <option value="">Selecciona una categoría</option>
                {categorias.map((categoria) => (
                  <option key={categoria.id} value={categoria.id}>
                    {categoria.nombre}
                  </option>
                ))}
              </select>
              {erroresCampo.categoria && (
                <small className="field-error">{erroresCampo.categoria}</small>
              )}
            </div>
            <label className="admin-checkbox" htmlFor="producto-disponible">
              <input
                checked={formData.disponible}
                id="producto-disponible"
                name="disponible"
                onChange={cambiarCampo}
                type="checkbox"
              />
              Disponible para la venta
            </label>
            {erroresCampo.disponible && (
              <small className="field-error">{erroresCampo.disponible}</small>
            )}
            <div className="admin-product-form__actions">
              <button
                className="button button--outline"
                disabled={guardando}
                onClick={cerrarFormulario}
                type="button"
              >
                Cancelar
              </button>
              <button
                className="button button--primary"
                disabled={guardando}
                type="submit"
              >
                {guardando ? 'Guardando...' : 'Guardar producto'}
              </button>
            </div>
          </form>
        </section>
      )}

      <form className="admin-filters" onSubmit={buscar}>
        <label className="visually-hidden" htmlFor="admin-buscar-producto">
          Buscar por nombre o código
        </label>
        <input
          id="admin-buscar-producto"
          onChange={(event) => setBusqueda(event.target.value)}
          placeholder="Buscar por nombre o código..."
          value={busqueda}
        />
        <label className="visually-hidden" htmlFor="admin-filtrar-categoria">
          Filtrar por categoría
        </label>
        <select
          id="admin-filtrar-categoria"
          onChange={(event) => {
            setCategoriaFiltro(event.target.value)
            setCargando(true)
            setErrorCarga('')
            setNotificacion(null)
          }}
          value={categoriaFiltro}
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
              cargarProductos(pagina?.current || 1)
            }}
            type="button"
          >
            Reintentar
          </button>
        </div>
      )}

      {cargando ? (
        <div className="empty-state" role="status">
          Cargando productos...
        </div>
      ) : productos.length === 0 ? (
        <div className="empty-state">No hay productos para mostrar.</div>
      ) : (
        <div className="admin-table-wrap">
          <table className="admin-table">
            <thead>
              <tr>
                <th scope="col">Código</th>
                <th scope="col">Producto</th>
                <th scope="col">Categoría</th>
                <th scope="col">Precio</th>
                <th scope="col">Stock</th>
                <th scope="col">Estado</th>
                <th scope="col">Acciones</th>
              </tr>
            </thead>
            <tbody>
              {productos.map((producto) => (
                <tr key={producto.id}>
                  <td data-label="Código">{producto.codigo}</td>
                  <td data-label="Producto">
                    <strong>{producto.nombre}</strong>
                  </td>
                  <td data-label="Categoría">{producto.categoria_nombre}</td>
                  <td data-label="Precio">{formatearPesos(producto.precio)}</td>
                  <td data-label="Stock">{producto.stock}</td>
                  <td data-label="Estado">
                    <span
                      className={`availability ${
                        producto.disponible
                          ? 'availability--available'
                          : 'availability--unavailable'
                      }`}
                    >
                      {producto.disponible ? 'Disponible' : 'No disponible'}
                    </span>
                  </td>
                  <td className="admin-table__actions" data-label="Acciones">
                    <button
                      className="button button--outline admin-action"
                      onClick={() => abrirEditar(producto)}
                      type="button"
                    >
                      Editar
                    </button>
                    <button
                      className="button button--outline button--danger admin-action"
                      disabled={eliminando === producto.id}
                      onClick={() => eliminarProducto(producto)}
                      type="button"
                    >
                      {eliminando === producto.id ? 'Eliminando...' : 'Eliminar'}
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {!cargando && pagina && (pagina.previous || pagina.next) && (
        <nav className="pagination" aria-label="Paginación de productos">
          <button
            className="button button--outline"
            disabled={!pagina.previous}
            onClick={() => {
              setCargando(true)
              cargarProductos(pagina.current - 1)
            }}
            type="button"
          >
            Anterior
          </button>
          <span>{pagina.count} productos</span>
          <button
            className="button button--outline"
            disabled={!pagina.next}
            onClick={() => {
              setCargando(true)
              cargarProductos(pagina.current + 1)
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
