import { useState, type FormEvent } from "react";
import { Link, useNavigate } from "react-router-dom";
import api from "../services/api";
import { useAuth } from "../context/AuthContext";
import type { AuthResponse } from "../types";

export default function LoginPage() {
  const { login } = useAuth();
  const navigate = useNavigate();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [saving, setSaving] = useState(false);

  async function submit(event: FormEvent) {
    event.preventDefault(); setError(""); setSaving(true);
    try {
      const { data } = await api.post<AuthResponse>("/auth/login", { email, password });
      login(data); navigate("/patients", { replace: true });
    } catch (e: any) { setError(e.response?.data?.detail || "Could not sign in. Check your connection and credentials."); }
    finally { setSaving(false); }
  }

  return <main className="auth-wrap"><form className="panel auth-panel" onSubmit={submit}>
    <p className="eyebrow">MEDVISION AI · LOCAL WORKSPACE</p><h1>Sign in</h1>
    <p className="muted">Sign in to access the patient registry.</p>
    {error && <p className="notice error" role="alert">{error}</p>}
    <label>Email<input autoComplete="email" type="email" required value={email} onChange={e => setEmail(e.target.value)} /></label>
    <label>Password<input autoComplete="current-password" type="password" required value={password} onChange={e => setPassword(e.target.value)} /></label>
    <button className="button primary full" disabled={saving}>{saving ? "Signing in…" : "Sign in"}</button>
    <p className="muted center">New here? <Link to="/register">Create a clinician account</Link></p>
  </form></main>;
}
