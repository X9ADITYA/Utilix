import {getCurrentIdToken} from './Auth.jsx'
import {coachUrl} from './runtime.js'
export async function coachFetch(body, signal) {
  if (!coachUrl) throw new Error('Coach is not available')
  const token = await getCurrentIdToken()
  const headers = {'Content-Type':'application/json'}
  if (token) headers.Authorization = `Bearer ${token}`
  return fetch(coachUrl,{method:'POST',headers,body:JSON.stringify(body),signal})
}
