import { Activity, ArrowUpRight, HeartPulse, ShieldCheck } from "lucide-react";

const checks = [
  "Patient-centred records and imaging workflows",
  "DenseNet-121 chest X-ray analysis foundation",
  "Clinician review before reports are signed off",
];

export default function App() {
  return (
    <main className="page-shell">
      <header className="topbar">
        <a className="brand" href="#home" aria-label="MedVision AI home">
          <span className="brand-mark"><HeartPulse size={19} strokeWidth={2.2} /></span>
          <span>MedVision <b>AI</b></span>
        </a>
        <span className="environment"><span /> Local development
        </span>
      </header>

      <section className="hero" id="home">
        <div className="hero-copy">
          <p className="eyebrow">Radiology intelligence workspace</p>
          <h1>Clearer workflows<br /><em>for chest imaging.</em></h1>
          <p className="intro">
            A development foundation for bringing X-ray analysis, clinical context,
            and review together in one clinician-led workspace.
          </p>
          <a className="primary-link" href="#foundation">Explore the foundation <ArrowUpRight size={17} /></a>
        </div>
        <div className="visual-card" aria-label="AI analysis status illustration">
          <div className="scan-frame">
            <div className="scan-glow" />
            <div className="scan-lung left-lung" />
            <div className="scan-lung right-lung" />
            <div className="scan-spine" />
            <div className="scan-rib rib-one" /><div className="scan-rib rib-two" /><div className="scan-rib rib-three" />
            <span className="scan-tag">CHEST PA</span>
            <span className="scan-point point-one" /><span className="scan-point point-two" />
          </div>
          <div className="analysis-chip"><span className="chip-icon"><Activity size={16} /></span><span><b>Analysis ready</b><small>Clinician review required</small></span><span className="chip-dot" /></div>
          <div className="visual-label">DECISION SUPPORT <span>01 / 03</span></div>
        </div>
      </section>

      <section className="foundation" id="foundation">
        <div className="section-heading">
          <p className="eyebrow">Built for a considered workflow</p>
          <h2>A foundation for better review.</h2>
        </div>
        <div className="feature-grid">
          {checks.map((item, index) => (
            <article className="feature-card" key={item}>
              <span className="feature-icon">{index === 2 ? <ShieldCheck size={18} /> : <Activity size={18} />}</span>
              <span className="feature-number">0{index + 1}</span>
              <h3>{item}</h3>
            </article>
          ))}
        </div>
        <p className="clinical-note">AI outputs are preliminary decision-support information and must be reviewed by a qualified healthcare professional.</p>
      </section>
      <footer><span>MEDVISION AI</span><span>Milestone 1 · Environment and architecture foundation</span></footer>
    </main>
  );
}
