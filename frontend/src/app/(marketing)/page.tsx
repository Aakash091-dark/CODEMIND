import Link from "next/link";
import {
  ArrowRight,
  Boxes,
  Check,
  ChevronRight,
  Code2,
  Github,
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
        <div className="marketing-actions"><Link className="marketing-signin" href="/login">Sign in</Link><Link className="marketing-button subtle-button" href="/dashboard">Open demo <ArrowRight size={14} /></Link><Link className="marketing-button" href="/register">Get started <ArrowRight size={14} /></Link></div>
      </header>
      <section className="hero-section">
        <div className="hero-copy">
          <div className="announcement"><span /> REPOSITORY INTELLIGENCE FOR ENGINEERING TEAMS <ChevronRight size={12} /></div>
          <h1>Your codebase,<br /><span>understood.</span></h1>
          <p>Make complex software easier to navigate. Explore your code, understand how it connects, and get answers grounded in your source.</p>
          <div className="hero-actions"><Link className="marketing-button hero-primary" href="/dashboard"><Github size={16} /> Explore the demo <ArrowRight size={15} /></Link><Link className="hero-secondary" href="/features">See how it works <ArrowRight size={14} /></Link></div>
          <div className="hero-trust"><span><Check size={13} /> Source-linked answers</span><span><Check size={13} /> Human-controlled actions</span><span><Check size={13} /> No training on your code</span></div>
        </div>
        <div className="hero-product" aria-label="CODEMIND product preview">
          <div className="preview-topbar"><div className="preview-brand"><span className="preview-mark"><i /><i /><i /><i /></span>codemind</div><div className="preview-crumb">acme <ChevronRight size={11} /> platform-api</div><span className="preview-avatar">AC</span></div>
          <div className="preview-body">
            <aside className="preview-sidebar"><span className="preview-section-title">WORKSPACE</span><div className="preview-nav active"><Boxes size={13} /> Repositories</div><div className="preview-nav"><Sparkles size={13} /> AI assistant</div><span className="preview-section-title">INTELLIGENCE</span><div className="preview-nav"><ShieldCheck size={13} /> Code analysis <i className="preview-count">12</i></div><div className="preview-nav"><GitBranch size={13} /> Dependencies</div><div className="preview-nav"><Code2 size={13} /> Test generation</div></aside>
            <div className="preview-content"><div className="preview-eyebrow">REPOSITORY OVERVIEW</div><div className="preview-title">platform-api <span className="preview-indexed"><i /> Indexed</span></div><div className="preview-description">A Python service for user identity, billing, and account management.</div><div className="preview-metrics"><div><span>FILES INDEXED</span><strong>1,284</strong></div><div><span>CODE HEALTH</span><strong>92<span className="metric-unit">/100</span></strong></div><div><span>OPEN ISSUES</span><strong>08</strong></div></div><div className="preview-ask"><div className="preview-ai"><Sparkles size={13} /></div><div><strong>Ask your codebase</strong><span>How does authentication work?</span></div><div className="preview-send"><ArrowRight size={13} /></div></div><div className="preview-answer"><div className="answer-label"><Sparkles size={12} /> CODEMIND ANSWER</div><p>Authentication is handled by middleware that validates bearer tokens before requests reach protected routes.</p><div className="preview-source"><Code2 size={12} /><strong>src/auth/middleware.py</strong><span>Lines 18–42</span></div></div></div>
          </div>
          <div className="preview-foot"><span><ShieldCheck size={11} /> Answers link back to indexed source</span><span>Preview data</span></div>
        </div>
        <div className="hero-glow" />
      </section>
      <section className="customer-strip"><span>BUILT FOR THE PEOPLE WHO BUILD SOFTWARE</span><div><span><Code2 size={13} /> Engineering</span><span><GitBranch size={13} /> Platform teams</span><span><ShieldCheck size={13} /> Security</span><span><Boxes size={13} /> Architecture</span></div></section>
      <section className="capabilities-section" id="features"><div className="section-intro"><span className="section-eyebrow">A LITTLE MORE CLARITY</span><h2>Understand the system.<br />Not just the files.</h2><p>CODEMIND brings code search, analysis, and architecture context into one place—so your team can spend less time tracing and more time building.</p></div><div className="capability-grid">{capabilities.map(({ icon: Icon, title, copy }, index) => <article className="capability-card" key={title}><div className={`capability-icon tone-${index}`}><Icon size={18} /></div><h3>{title}</h3><p>{copy}</p><Link href="/features">Explore <ArrowRight size={13} /></Link></article>)}</div></section>
      <section className="privacy-section"><div className="privacy-emblem"><ShieldCheck size={21} /></div><div><span className="section-eyebrow">BUILT WITH CARE</span><h2>Your code deserves<br />a thoughtful boundary.</h2><p>Repository access, AI assistance, and generated actions should be explicit and controlled. CODEMIND’s product direction puts source visibility, privacy, and human approval first.</p><Link href="/features">How we approach security <ArrowRight size={14} /></Link></div><div className="privacy-points"><div><span><Check size={13} /></span><strong>Ground answers in evidence</strong><small>Trace explanations to the underlying source.</small></div><div><span><Check size={13} /></span><strong>Keep people in control</strong><small>Review suggestions before they change your code.</small></div><div><span><Check size={13} /></span><strong>Be clear about the demo</strong><small>Sample data is identified—not presented as live analysis.</small></div></div></section>
      <section className="cta-section"><div><span className="section-eyebrow">TAKE A LOOK AROUND</span><h2>See your codebase from<br />a different angle.</h2><p>Explore the CODEMIND workspace preview and its repository intelligence workflows.</p></div><Link className="marketing-button hero-primary" href="/dashboard">Open the demo <ArrowRight size={15} /></Link></section>
      <footer className="marketing-footer"><Link className="marketing-brand" href="/"><span className="brand-mark"><i /><i /><i /><i /></span><strong>code<span>mind</span></strong></Link><span>© 2026 CODEMIND. Your codebase, understood.</span><div><Link href="/features">Features</Link><Link href="/pricing">Pricing</Link><Link href="/login">Sign in</Link></div></footer>
    </main>
  );
}
