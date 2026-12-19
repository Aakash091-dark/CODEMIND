import Link from "next/link";
import AuthForm from "@/components/auth/auth-form";

export default function LoginPage() {
  return (
    <main className="auth-page">
      <Link href="/" className="marketing-brand auth-brand">
        <span className="brand-mark"><i /><i /><i /><i /></span>
        <strong>code<span>mind</span></strong>
      </Link>
      <section className="auth-card">
        <span className="section-eyebrow">WELCOME BACK</span>
        <h1>Sign in to your workspace</h1>
        <p>Access your CODEMIND workspace.</p>
        <AuthForm mode="signin" />
        <div className="auth-divider"><span /> OR <span /></div>
        <span className="auth-bottom">New to CODEMIND? <Link href="/register">Create an account</Link></span>
      </section>
      <Link className="auth-back" href="/">← Back to CODEMIND</Link>
    </main>
  );
}
