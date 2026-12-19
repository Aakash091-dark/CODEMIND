import Link from "next/link";
import { ArrowRight, Check } from "lucide-react";

export default function RegisterPage() {
  return <main className="auth-page"><Link href="/" className="marketing-brand auth-brand"><span className="brand-mark"><i /><i /><i /><i /></span><strong>code<span>mind</span></strong></Link><section className="auth-card"><span className="section-eyebrow">GET STARTED</span><h1>A clearer view of your code.</h1><p>Accounts and team workspaces are coming soon. Take a look at the product preview in the meantime.</p><div className="auth-benefits"><span><Check size={14} /> Browse the workspace</span><span><Check size={14} /> Explore code intelligence</span><span><Check size={14} /> No account needed for the demo</span></div><Link className="marketing-button auth-submit" href="/dashboard">Explore demo workspace <ArrowRight size={15} /></Link><div className="auth-divider"><span /> PREVIEW MODE <span /></div><span className="auth-bottom">Already have an account? <Link href="/login">Sign in</Link></span></section><Link className="auth-back" href="/">← Back to CODEMIND</Link></main>;
}
