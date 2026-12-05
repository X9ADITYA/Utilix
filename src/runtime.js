const local = ['localhost', '127.0.0.1', '::1'].includes(window.location.hostname)
export const coachUrl = import.meta.env.VITE_COACH_API_URL || (local ? 'http://localhost:8505/api/coach' : null)
export const streamlitUrl = import.meta.env.VITE_STREAMLIT_URL || (local ? 'http://localhost:8504' : null)
export const hostedPreview = !local && !coachUrl
