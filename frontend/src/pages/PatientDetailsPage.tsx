import { useCallback, useEffect, useState, type FormEvent } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";
import api from "../services/api";
import { useAuth } from "../context/AuthContext";
import type { Patient, PatientInput } from "../types";

export default function PatientDetailsPage() {
  const { id } = useParams();
  const navigate = useNavigate();
  const { user } = useAuth();
  const [patient, setPatient] = useState<Patient | null>(null);
  const [form, setForm] = useState<PatientInput | null>(null);
  const [ageInput, setAgeInput] = useState("");
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");

  const load = useCallback(async () => {
    if (!id) return;
    setLoading(true); setError("");
    try {
      const { data } = await api.get<Patient>(`/patients/${id}`);
      setPatient(data);
      setForm({
        full_name: data.full_name, date_of_birth: data.date_of_birth, age: data.age,
        gender: data.gender, contact_phone: data.contact_phone, contact_email: data.contact_email,
        blood_group: data.blood_group, medical_history: data.medical_history, allergies: data.allergies,
      });
      setAgeInput(data.age == null ? "" : String(data.age));
    } catch (e: any) { setError(e.response?.data?.detail || "Could not load this patient."); }
    finally { setLoading(false); }
  }, [id]);

  useEffect(() => { void load(); }, [load]);

  async function save(event: FormEvent) {
    event.preventDefault(); if (!id || !form) return;
    setSaving(true); setError("");
    try { const { data } = await api.put<Patient>(`/patients/${id}`, { ...form, age: ageInput ? Number(ageInput) : null }); setPatient(data); setForm({ ...form, age: data.age }); }
    catch (e: any) { setError(e.response?.data?.detail || "Could not update this patient."); }
    finally { setSaving(false); }
  }

  async function remove() {
    if (!id || !window.confirm("Delete this patient and associated records? This cannot be undone.")) return;
    setError("");
    try { await api.delete(`/patients/${id}`); navigate("/patients", { replace: true }); }
    catch (e: any) { setError(e.response?.data?.detail || "Could not delete this patient."); }
  }

  if (loading) return <div className="page-content"><p className="empty-state">Loading patient…</p></div>;
  if (!patient || !form) return <div className="page-content"><div className="notice error">{error || "Patient not found."}</div><Link to="/patients">← Back to patients</Link></div>;

  const field = (name: keyof PatientInput, label: string, type = "text") => <label>{label}<input type={type} value={String(form[name] ?? "")} onChange={e => setForm({ ...form, [name]: e.target.value })} /></label>;

  return <div className="page-content">
    <div className="page-heading"><div><Link className="text-link" to="/patients">← Patient registry</Link><p className="eyebrow">{patient.patient_uid}</p><h1>{patient.full_name}</h1><p className="muted">{patient.examination_count} linked examinations</p></div>
      {user?.role_name === "admin" && <button className="button danger" onClick={() => void remove()}>Delete patient</button>}</div>
    <div className="notice clinical">Patient records are intended for local development and synthetic data until the system receives appropriate clinical and security validation.</div>
    {error && <div className="notice error" role="alert">{error}</div>}
    <form className="panel form-panel" onSubmit={save}>
      <h2>Demographics and history</h2>
      <div className="form-grid">
        {field("full_name", "Full name")}
        <label>Age<input type="number" min="0" max="130" value={ageInput} onChange={e => setAgeInput(e.target.value)} /></label>
        <label>Date of birth<input type="date" value={form.date_of_birth || ""} onChange={e => setForm({ ...form, date_of_birth: e.target.value || null })} /></label>
        <label>Gender<select value={form.gender} onChange={e => setForm({ ...form, gender: e.target.value })}><option>Unspecified</option><option>Female</option><option>Male</option><option>Other</option></select></label>
        <label>Blood group<select value={form.blood_group} onChange={e => setForm({ ...form, blood_group: e.target.value })}><option>Unknown</option>{["A+","A-","B+","B-","AB+","AB-","O+","O-"].map(v => <option key={v}>{v}</option>)}</select></label>
        {field("contact_phone", "Phone", "tel")}{field("contact_email", "Email", "email")}
      </div>
      <label>Medical history<textarea rows={4} value={form.medical_history} onChange={e => setForm({ ...form, medical_history: e.target.value })} /></label>
      <label>Allergies<textarea rows={3} value={form.allergies} onChange={e => setForm({ ...form, allergies: e.target.value })} /></label>
      <div className="form-actions"><button className="button primary" disabled={saving}>{saving ? "Saving…" : "Save changes"}</button><span className="muted">Last updated {new Date(patient.updated_at).toLocaleString()}</span></div>
    </form>
  </div>;
}
