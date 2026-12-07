import { useCallback, useEffect, useState, type FormEvent } from "react";
import { Link } from "react-router-dom";
import api from "../services/api";
import type { Patient, PatientInput } from "../types";

const emptyForm: PatientInput = {
  full_name: "", age: null, date_of_birth: null, gender: "Unspecified", contact_phone: "",
  contact_email: "", blood_group: "Unknown", medical_history: "", allergies: "None reported", is_synthetic: true,
};

export default function PatientsPage() {
  const [patients, setPatients] = useState<Patient[]>([]);
  const [searchInput, setSearchInput] = useState("");
  const [search, setSearch] = useState("");
  const [gender, setGender] = useState("");
  const [bloodGroup, setBloodGroup] = useState("");
  const [form, setForm] = useState<PatientInput>(emptyForm);
  const [ageInput, setAgeInput] = useState("");
  const [showForm, setShowForm] = useState(false);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");

  const load = useCallback(async () => {
    setLoading(true); setError("");
    try {
      const { data } = await api.get<Patient[]>("/patients", { params: { search: search || undefined, gender: gender || undefined, blood_group: bloodGroup || undefined } });
      setPatients(data);
    } catch (e: any) { setError(e.response?.data?.detail || "Could not load patient records."); }
    finally { setLoading(false); }
  }, [search, gender, bloodGroup]);

  useEffect(() => { void load(); }, [load]);

  async function createPatient(event: FormEvent) {
    event.preventDefault(); setSaving(true); setError("");
    try {
      await api.post<Patient>("/patients", { ...form, age: ageInput ? Number(ageInput) : null });
      setForm(emptyForm); setAgeInput(""); setShowForm(false); await load();
    } catch (e: any) { setError(e.response?.data?.detail || "Could not save the patient record."); }
    finally { setSaving(false); }
  }

  return <div className="page-content">
    <div className="page-heading"><div><p className="eyebrow">PATIENT CARE</p><h1>Patient registry</h1><p className="muted">Search and maintain patient demographics and clinical history.</p></div><button className="button primary" onClick={() => setShowForm(v => !v)}>{showForm ? "Close form" : "+ Register patient"}</button></div>
    <div className="notice clinical">Use synthetic records for local demonstrations. Clinical information requires review by qualified staff.</div>
    {error && <div className="notice error" role="alert">{error}</div>}
    {showForm && <form className="panel form-panel" onSubmit={createPatient}>
      <h2>New patient</h2>
      <div className="form-grid">
        <label>Full name<input required minLength={2} maxLength={150} value={form.full_name} onChange={e => setForm({ ...form, full_name: e.target.value })} /></label>
        <label>Age<input type="number" min="0" max="130" value={ageInput} onChange={e => setAgeInput(e.target.value)} /></label>
        <label>Date of birth<input type="date" value={form.date_of_birth || ""} onChange={e => setForm({ ...form, date_of_birth: e.target.value || null })} /></label>
        <label>Gender<select value={form.gender} onChange={e => setForm({ ...form, gender: e.target.value })}><option>Unspecified</option><option>Female</option><option>Male</option><option>Other</option></select></label>
        <label>Blood group<select value={form.blood_group} onChange={e => setForm({ ...form, blood_group: e.target.value })}><option>Unknown</option>{["A+","A-","B+","B-","AB+","AB-","O+","O-"].map(v => <option key={v}>{v}</option>)}</select></label>
        <label>Phone<input maxLength={40} value={form.contact_phone} onChange={e => setForm({ ...form, contact_phone: e.target.value })} /></label>
        <label>Email<input type="email" maxLength={150} value={form.contact_email} onChange={e => setForm({ ...form, contact_email: e.target.value })} /></label>
      </div>
      <label>Medical history<textarea rows={3} value={form.medical_history} onChange={e => setForm({ ...form, medical_history: e.target.value })} /></label>
      <label>Allergies<textarea rows={2} value={form.allergies} onChange={e => setForm({ ...form, allergies: e.target.value })} /></label>
      <div className="form-actions"><button className="button primary" disabled={saving}>{saving ? "Saving…" : "Save patient"}</button><button type="button" className="button secondary" onClick={() => setShowForm(false)}>Cancel</button></div>
    </form>}
    <section className="panel">
      <form className="filters" onSubmit={e => { e.preventDefault(); setSearch(searchInput.trim()); }}>
        <label className="search-field">Search<input placeholder="Name, patient ID, or email" value={searchInput} onChange={e => setSearchInput(e.target.value)} /></label>
        <label>Gender<select value={gender} onChange={e => setGender(e.target.value)}><option value="">All genders</option><option>Female</option><option>Male</option><option>Other</option><option>Unspecified</option></select></label>
        <label>Blood group<select value={bloodGroup} onChange={e => setBloodGroup(e.target.value)}><option value="">All groups</option>{["Unknown","A+","A-","B+","B-","AB+","AB-","O+","O-"].map(v => <option key={v}>{v}</option>)}</select></label>
        <button className="button secondary">Search</button>
      </form>
      {loading ? <p className="empty-state">Loading patient records…</p> : patients.length === 0 ? <p className="empty-state">No patients found. Register a patient or adjust your search.</p> :
        <div className="table-wrap"><table><thead><tr><th>Patient ID</th><th>Name</th><th>Age / Gender</th><th>Blood group</th><th>Exams</th><th>Updated</th><th /></tr></thead><tbody>
          {patients.map(patient => <tr key={patient.id}><td><span className="patient-id">{patient.patient_uid}</span></td><td><Link to={`/patients/${patient.id}`}>{patient.full_name}</Link></td><td>{patient.age ?? "—"} / {patient.gender}</td><td>{patient.blood_group}</td><td>{patient.examination_count}</td><td>{new Date(patient.updated_at).toLocaleDateString()}</td><td><Link className="text-link" to={`/patients/${patient.id}`}>Open →</Link></td></tr>)}
        </tbody></table></div>}
    </section>
  </div>;
}
