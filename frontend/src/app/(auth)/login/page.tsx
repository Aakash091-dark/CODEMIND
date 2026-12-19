import Link from "next/link";
import { ArrowRight } from "lucide-react";

export default function LoginPage() {
  return <main className="auth-page"><Link href="/" className="marketing-brand auth-brand"><span className="brand-mark"><i /><i /><i /><i /></span><strong>code<span>mind</span></strong></Link><section className="auth-card"><span className="section-eyebrow">WELCOME BACK</span><h1>Sign in to your workspace</h1><p>Authentication is not connected in this preview. You can explore the sample workspace without signing in.</p><Link className="marketing-button auth-submit" href="/dashboard">Explore demo workspace <ArrowRight size={15} /></Link><div className="auth-divider"><span /> PREVIEW MODE <span /></div><span className="auth-bottom">New to CODEMIND? <Link href="/register">Create an account</Link></span></section><Link className="auth-back" href="/">← Back to CODEMIND</Link></main>;
}
