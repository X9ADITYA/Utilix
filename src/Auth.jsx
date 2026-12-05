import React, { useEffect, useState } from 'react'
import { initializeApp, getApps } from 'firebase/app'
import { getAuth, GoogleAuthProvider, onAuthStateChanged, signInWithPopup, signInWithEmailAndPassword, createUserWithEmailAndPassword, sendPasswordResetEmail, signOut } from 'firebase/auth'
import logo from '../assets/utilix_logo.png'
import './auth.css'

const config = {
  apiKey: import.meta.env.VITE_FIREBASE_API_KEY,
  authDomain: import.meta.env.VITE_FIREBASE_AUTH_DOMAIN,
  projectId: import.meta.env.VITE_FIREBASE_PROJECT_ID,
  appId: import.meta.env.VITE_FIREBASE_APP_ID,
}
export const authEnabled = Object.values(config).every(Boolean)
const auth = authEnabled ? getAuth(getApps()[0] || initializeApp(config)) : null
export const getCurrentUserId = () => auth?.currentUser?.uid || 'local'
export const getCurrentIdToken = () => auth?.currentUser?.getIdToken() || Promise.resolve(null)
export const logout = () => auth && signOut(auth)

export function AuthGate({children}) {
  const [user,setUser]=useState(null), [checking,setChecking]=useState(authEnabled)
  const [mode,setMode]=useState('signin'), [email,setEmail]=useState(''), [password,setPassword]=useState('')
  const [busy,setBusy]=useState(false), [notice,setNotice]=useState('')
  useEffect(()=>{if(!auth)return;return onAuthStateChanged(auth,u=>{setUser(u);setChecking(false)})},[])
  if(!authEnabled) return import.meta.env.PROD
    ? <div className="auth-loading" role="alert">Sign-in is not configured. Ask the Utilix administrator to complete Firebase setup.</div>
    : children
  if(checking)return <div className="auth-loading">Opening Utilix…</div>
  if(user)return children
  const friendly = err => ({'auth/invalid-credential':'The email or password is incorrect.','auth/email-already-in-use':'An account already uses that email. Try signing in.','auth/weak-password':'Choose a stronger password.','auth/invalid-email':'Enter a valid email address.','auth/popup-closed-by-user':'The Google sign-in window was closed.','auth/operation-not-allowed':'This sign-in method is not enabled in Firebase yet.','auth/unauthorized-domain':'This domain is not enabled for sign-in yet.'}[err.code] || 'Sign-in could not be completed. Please try again.')
  const run = async action => { setBusy(true);setNotice('');try{await action()}catch(err){setNotice(friendly(err))}finally{setBusy(false)} }
  const submit = e => {e.preventDefault();run(()=>mode==='signup'?createUserWithEmailAndPassword(auth,email,password):signInWithEmailAndPassword(auth,email,password))}
  const reset = () => {if(!email.trim()){setNotice('Enter your email first, then choose Reset password.');return}run(async()=>{await sendPasswordResetEmail(auth,email);setNotice('If the email is eligible, a password reset message will be sent.')})}
  return <main className="auth-screen"><div className="auth-orb one"/><div className="auth-orb two"/><section className="auth-card"><div className="auth-logo"><img src={logo} alt="Utilix"/></div><span className="auth-tagline">Empowering Minds. Mastering Utilities.</span><div className="auth-heading"><span>YOUR UTILITY LEARNING JOURNEY</span><h1>{mode==='signin'?'Welcome back.':'Start learning with Utilix.'}</h1><p>Learn how utility work happens, practise decisions and build your confidence.</p></div><button className="auth-google" disabled={busy} onClick={()=>run(()=>signInWithPopup(auth,new GoogleAuthProvider()))}><span aria-hidden="true">G</span> Continue with Google</button><div className="auth-divider"><span/>or use email<span/></div><form onSubmit={submit}><label>Email address<input type="email" autoComplete="email" value={email} onChange={e=>setEmail(e.target.value)} required/></label><label>Password<input type="password" autoComplete={mode==='signup'?'new-password':'current-password'} value={password} onChange={e=>setPassword(e.target.value)} required minLength={6}/></label>{notice&&<p className="auth-notice" role="status">{notice}</p>}<button className="auth-submit" disabled={busy}>{busy?'Please wait…':mode==='signup'?'Create account':'Sign in'}</button></form>{mode==='signin'&&<button className="auth-link" disabled={busy} onClick={reset}>Forgot your password?</button>}<p className="auth-switch">{mode==='signin'?"New to Utilix? ":'Already have an account? '}<button className="auth-link" onClick={()=>{setMode(mode==='signin'?'signup':'signin');setNotice('')}}>{mode==='signin'?'Create an account':'Sign in'}</button></p></section></main>
}
