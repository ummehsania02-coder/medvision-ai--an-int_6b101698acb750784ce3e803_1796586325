import { BrowserRouter, Link, Navigate, Outlet, Route, Routes, useLocation, useNavigate } from "react-router-dom";
import { AuthProvider, useAuth } from "./context/AuthContext";
import LoginPage from "./pages/LoginPage";
import PatientDetailsPage from "./pages/PatientDetailsPage";
import PatientsPage from "./pages/PatientsPage";
import RegisterPage from "./pages/RegisterPage";

function ProtectedLayout() {
  const { user, isLoading, logout } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();
  if (isLoading) return <main className="auth-wrap"><p className="muted">Checking your session…</p></main>;
  if (!user) return <Navigate to="/login" replace state={{ from: location.pathname }} />;
  return <div className="app-shell">
    <header className="app-header">
      <Link className="brand" to="/patients"><span className="brand-icon">M</span><span>MedVision <b>AI</b></span></Link>
      <nav><Link to="/patients">Patients</Link></nav>
      <div className="user-actions"><span className="user-label">{user.full_name}<small>{user.role_display_name}</small></span><button className="button secondary small" onClick={async () => { await logout(); navigate("/login", { replace: true }); }}>Sign out</button></div>
    </header>
    <Outlet />
    <footer className="app-footer">MEDVISION AI <span>Patient management · Local development</span></footer>
  </div>;
}

export default function App() {
  return <BrowserRouter><AuthProvider><Routes>
    <Route path="/login" element={<LoginPage />} />
    <Route path="/register" element={<RegisterPage />} />
    <Route element={<ProtectedLayout />}>
      <Route path="/patients" element={<PatientsPage />} />
      <Route path="/patients/:id" element={<PatientDetailsPage />} />
    </Route>
    <Route path="/" element={<Navigate to="/patients" replace />} />
    <Route path="*" element={<Navigate to="/patients" replace />} />
  </Routes></AuthProvider></BrowserRouter>;
}
