import Link from "next/link";
import { ArrowRight } from "lucide-react";

export default function PricingPage() {
  return (
    <main className="marketing inner-marketing">
      <header className="marketing-header">
        <Link className="marketing-brand" href="/">
          <span className="brand-mark"><i /><i /><i /><i /></span>
          <strong>code<span>mind</span></strong>
        </Link>
        <nav>
          <Link href="/features">Features</Link>
          <Link href="/pricing">Pricing</Link>
        </nav>
        <div className="marketing-actions">
          <Link className="marketing-signin" href="/login">Sign in</Link>
          <Link className="marketing-button" href="/register">
            Create account <ArrowRight size={14} />
          </Link>
        </div>
      </header>
      <section className="inner-page-heading">
        <span className="section-eyebrow">PRICING</span>
        <h1>Pricing information<br />is not available yet.</h1>
        <p>We will publish plan details when pricing is finalized.</p>
      </section>
      <section className="pricing-unavailable">
        <p>No plans or prices are being shown until they are confirmed.</p>
        <Link className="marketing-button hero-primary" href="/register">
          Create an account <ArrowRight size={14} />
        </Link>
      </section>
    </main>
  );
}
