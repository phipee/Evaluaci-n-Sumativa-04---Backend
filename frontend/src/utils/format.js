const clpFormatter = new Intl.NumberFormat('es-CL', {
  style: 'currency',
  currency: 'CLP',
  maximumFractionDigits: 0,
})

export function formatearPesos(valor) {
  return clpFormatter.format(Number(valor) || 0)
}
