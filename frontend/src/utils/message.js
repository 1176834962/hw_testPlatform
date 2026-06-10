let timer = null

export function showMessage(text, type = 'info') {
  let el = document.getElementById('global-toast')
  if (!el) {
    el = document.createElement('div')
    el.id = 'global-toast'
    document.body.appendChild(el)
  }
  el.className = `toast toast-${type}`
  el.textContent = text
  el.style.display = 'block'
  clearTimeout(timer)
  timer = setTimeout(() => {
    el.style.display = 'none'
  }, 2800)
}

export const message = {
  success: (t) => showMessage(t, 'success'),
  error: (t) => showMessage(t, 'error'),
  info: (t) => showMessage(t, 'info'),
}
