import Link from "next/link";
import { Activity, ArrowRight, Boxes, GitBranch, ShieldCheck, Sparkles } from "lucide-react";

const features = [
  { icon: Boxes, title: "Repository intelligence", text: "Build a browsable, commit-aware view of source, symbols, and project structure." },
  { icon: Sparkles, title: "Grounded code assistance", text: "Ask repository questions and connect explanations to verifiable source references." },
  { icon: ShieldCheck, title: "Evidence-led analysis", text: "Bring established static-analysis tools together with actionable findings." },
  { icon: GitBranch, title: "Dependency understanding", text: "Explore relationships across modules, services, and the code that connects them." },
  { icon: Activity, title: "Engineering insights", text: "Track quality and change patterns over time with meaningful context." }
];

export default function FeaturesPage() {
  return (
    <main className="marketing inner-marketing">
      <header className="marketing-header"><Link className="marketing-brand" href="/"><span className="brand-mark"><i /><i /><i /><i /></span><strong>code<span>mind</span></strong></Link><nav><Link href="/features">Features</Link><Link href="/pricing">Pricing</Link></nav><div className="marketing-actions"><Link className="marketing-signin" href="/login">Sign in</Link><Link className="marketing-button" href="/dashboard">Open demo <ArrowRight size={14} /></Link></div></header>
      <section className="inner-page-heading"><span className="section-eyebrow">ONE SHARED INTELLIGENCE LAYER</span><h1>More context for<br />every engineering task.</h1><p>CODEMIND connects repository evidence to the tools teams use to understand, improve, and maintain software.</p></section>
      <section className="features-list">{features.map(({ icon: Icon, title, text }, index) => <article key={title}><span className="feature-number">0{index + 1}</span><div className="feature-icon"><Icon size={19} /></div><div><h2>{title}</h2><p>{text}</p></div></article>)}</section>
      <div className="inner-cta"><p>Explore the product interface with clearly labeled sample data.</p><Link className="marketing-button hero-primary" href="/dashboard">Open the demo <ArrowRight size={14} /></Link></div>
    </main>
  );
}
