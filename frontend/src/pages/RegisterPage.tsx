import { useState, type FormEvent } from "react";
import { Link, useNavigate } from "react-router-dom";
import api from "../services/api";
import { useAuth } from "../context/AuthContext";
import type { AuthResponse } from "../types";

export default function RegisterPage() {
  const { login } = useAuth();
  const navigate = useNavigate();
  const [fullName, setFullName] = useState("");
  const [email, setEmail] = useState("");
  const [department, setDepartment] = useState("Diagnostic Radiology");
  const [licenseNumber, setLicenseNumber] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [saving, setSaving] = useState(false);

  async function submit(event: FormEvent) {
    event.preventDefault(); setError(""); setSaving(true);
    try {
      await api.post("/auth/register", { full_name: fullName, email, password, department, license_number: licenseNumber });
      const { data } = await api.post<AuthResponse>("/auth/login", { email, password });
      login(data); navigate("/patients", { replace: true });
    } catch (e: any) { setError(e.response?.data?.detail || "Could not create the account."); }
    finally { setSaving(false); }
  }

  return <main className="auth-wrap"><form className="panel auth-panel" onSubmit={submit}>
    <p className="eyebrow">MEDVISION AI · LOCAL WORKSPACE</p><h1>Create clinician account</h1>
    <p className="muted">New accounts receive the healthcare-professional role.</p>
    {error && <p className="notice error" role="alert">{error}</p>}
    <label>Full name<input autoComplete="name" required minLength={2} maxLength={150} value={fullName} onChange={e => setFullName(e.target.value)} /></label>
    <label>Email<input autoComplete="email" type="email" required value={email} onChange={e => setEmail(e.target.value)} /></label>
    <label>Department<input value={department} maxLength={120} onChange={e => setDepartment(e.target.value)} /></label>
    <label>License number<input value={licenseNumber} maxLength={80} onChange={e => setLicenseNumber(e.target.value)} /></label>
    <label>Password<input autoComplete="new-password" type="password" required minLength={8} maxLength={128} value={password} onChange={e => setPassword(e.target.value)} /></label>
    <button className="button primary full" disabled={saving}>{saving ? "Creating account…" : "Create account"}</button>
    <p className="muted center">Already registered? <Link to="/login">Sign in</Link></p>
  </form></main>;
}
