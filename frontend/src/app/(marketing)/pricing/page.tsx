import Link from "next/link";
import { ArrowRight, Check } from "lucide-react";

export default function PricingPage() {
  return (
    <main className="marketing inner-marketing">
      <header className="marketing-header"><Link className="marketing-brand" href="/"><span className="brand-mark"><i /><i /><i /><i /></span><strong>code<span>mind</span></strong></Link><nav><Link href="/features">Features</Link><Link href="/pricing">Pricing</Link></nav><div className="marketing-actions"><Link className="marketing-signin" href="/login">Sign in</Link><Link className="marketing-button" href="/dashboard">Open demo <ArrowRight size={14} /></Link></div></header>
      <section className="inner-page-heading"><span className="section-eyebrow">SIMPLE BY DESIGN</span><h1>Pricing that grows<br />with your team.</h1><p>Explore the product preview today. Production plans will follow once connected repository services are available.</p></section>
      <section className="pricing-grid"><article className="pricing-card"><span className="pricing-name">Preview</span><h2>Free</h2><p>Explore the CODEMIND workspace with sample repositories and interactive product screens.</p><ul><li><Check size={14} /> Interactive product demo</li><li><Check size={14} /> Sample code intelligence views</li><li><Check size={14} /> No repository connection required</li></ul><Link className="marketing-button subtle-button pricing-cta" href="/dashboard">Explore demo <ArrowRight size={14} /></Link></article><article className="pricing-card highlighted"><span className="pricing-name">Teams</span><h2>Coming soon</h2><p>Team plans will be announced when secure repository integrations and production indexing are ready.</p><ul><li><Check size={14} /> Repository-aware assistance</li><li><Check size={14} /> Shared engineering insights</li><li><Check size={14} /> Human-controlled workflows</li></ul><Link className="marketing-button pricing-cta" href="/features">Explore product direction <ArrowRight size={14} /></Link></article></section>
    </main>
  );
}
