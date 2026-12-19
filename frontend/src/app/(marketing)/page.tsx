import Link from "next/link";
import {
  ArrowRight,
  Boxes,
  Check,
  ChevronRight,
  Code2,
  GitBranch,
  Search,
  ShieldCheck,
  Sparkles
} from "lucide-react";

const capabilities = [
  { icon: Search, title: "Find the signal", copy: "Search symbols, files, and concepts across your repositories without losing the source." },
  { icon: ShieldCheck, title: "Understand risk", copy: "Surface code-quality and security findings with clear evidence and locations." },
  { icon: GitBranch, title: "See the connections", copy: "Explore how services, modules, and dependencies fit together." },
  { icon: Sparkles, title: "Ask better questions", copy: "Give engineers source-grounded context to understand unfamiliar code." }
];

export default function MarketingHome() {
  return (
    <main className="marketing">
      <header className="marketing-header">
        <Link className="marketing-brand" href="/"><span className="brand-mark"><i /><i /><i /><i /></span><strong>code<span>mind</span></strong></Link>
        <nav><Link href="/features">Features</Link><Link href="/pricing">Pricing</Link></nav>
        <div className="marketing-actions"><Link className="marketing-signin" href="/login">Sign in</Link><Link className="marketing-button" href="/register">Create account <ArrowRight size={14} /></Link></div>
      </header>
      <section className="hero-section">
        <div className="hero-copy">
          <div className="announcement"><span /> REPOSITORY INTELLIGENCE FOR ENGINEERING TEAMS <ChevronRight size={12} /></div>
          <h1>Your codebase,<br /><span>understood.</span></h1>
          <p>Make complex software easier to navigate. Explore your code, understand how it connects, and get answers grounded in your source.</p>
          <div className="hero-actions"><Link className="marketing-button hero-primary" href="/register">Create an account <ArrowRight size={15} /></Link><Link className="hero-secondary" href="/features">See how it works <ArrowRight size={14} /></Link></div>
          <div className="hero-trust"><span><Check size={13} /> Source-linked answers</span><span><Check size={13} /> Human-controlled actions</span><span><Check size={13} /> No training on your code</span></div>
        </div>
        <div className="hero-product" aria-label="CODEMIND product preview">
          <div className="preview-topbar"><div className="preview-brand"><span className="preview-mark"><i /><i /><i /><i /></span>codemind</div><div className="preview-crumb">Workspace <ChevronRight size={11} /> Repositories</div><span className="preview-status">NOT CONNECTED</span></div>
          <div className="preview-onboarding">
            <div className="preview-onboarding-icon"><Boxes size={22} /></div>
            <span className="preview-eyebrow">YOUR WORKSPACE</span>
            <h2>Connect a repository</h2>
            <p>Repository insights will appear here after a source-control connection is configured.</p>
            <div className="preview-placeholder-lines" aria-hidden="true"><i /><i /><i /></div>
          </div>
          <div className="preview-foot"><span><ShieldCheck size={11} /> Insights appear from connected source</span></div>
        </div>
        <div className="hero-glow" />
      </section>
      <section className="customer-strip"><span>BUILT FOR THE PEOPLE WHO BUILD SOFTWARE</span><div><span><Code2 size={13} /> Engineering</span><span><GitBranch size={13} /> Platform teams</span><span><ShieldCheck size={13} /> Security</span><span><Boxes size={13} /> Architecture</span></div></section>
      <section className="capabilities-section" id="features"><div className="section-intro"><span className="section-eyebrow">A LITTLE MORE CLARITY</span><h2>Understand the system.<br />Not just the files.</h2><p>CODEMIND brings code search, analysis, and architecture context into one place—so your team can spend less time tracing and more time building.</p></div><div className="capability-grid">{capabilities.map(({ icon: Icon, title, copy }, index) => <article className="capability-card" key={title}><div className={`capability-icon tone-${index}`}><Icon size={18} /></div><h3>{title}</h3><p>{copy}</p><Link href="/features">Explore <ArrowRight size={13} /></Link></article>)}</div></section>
      <section className="privacy-section"><div className="privacy-emblem"><ShieldCheck size={21} /></div><div><span className="section-eyebrow">BUILT WITH CARE</span><h2>Your code deserves<br />a thoughtful boundary.</h2><p>Repository access, AI assistance, and generated actions should be explicit and controlled. CODEMIND’s product direction puts source visibility, privacy, and human approval first.</p><Link href="/features">How we approach security <ArrowRight size={14} /></Link></div><div className="privacy-points"><div><span><Check size={13} /></span><strong>Ground answers in evidence</strong><small>Trace explanations to the underlying source.</small></div><div><span><Check size={13} /></span><strong>Keep people in control</strong><small>Review suggestions before they change your code.</small></div><div><span><Check size={13} /></span><strong>Show source-backed insights</strong><small>Use repository data rather than invented examples.</small></div></div></section>
      <section className="cta-section"><div><span className="section-eyebrow">GET STARTED</span><h2>Start with your<br />own workspace.</h2><p>Create an account and connect source data when integrations are available.</p></div><Link className="marketing-button hero-primary" href="/register">Create an account <ArrowRight size={15} /></Link></section>
      <footer className="marketing-footer"><Link className="marketing-brand" href="/"><span className="brand-mark"><i /><i /><i /><i /></span><strong>code<span>mind</span></strong></Link><span>© 2026 CODEMIND. Your codebase, understood.</span><div><Link href="/features">Features</Link><Link href="/pricing">Pricing</Link><Link href="/login">Sign in</Link></div></footer>
    </main>
  );
}
