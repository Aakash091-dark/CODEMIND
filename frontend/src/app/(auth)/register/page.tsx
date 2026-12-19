import Link from "next/link";
import AuthForm from "@/components/auth/auth-form";

export default function RegisterPage() {
  return (
    <main className="auth-page">
      <Link href="/" className="marketing-brand auth-brand">
        <span className="brand-mark"><i /><i /><i /><i /></span>
        <strong>code<span>mind</span></strong>
      </Link>
      <section className="auth-card">
        <span className="section-eyebrow">GET STARTED</span>
        <h1>Create your account</h1>
        <p>Create a secure CODEMIND account to get started.</p>
        <AuthForm mode="signup" />
        <div className="auth-divider"><span /> OR <span /></div>
        <span className="auth-bottom">Already have an account? <Link href="/login">Sign in</Link></span>
      </section>
      <Link className="auth-back" href="/">← Back to CODEMIND</Link>
    </main>
  );
}
