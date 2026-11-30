"use client";
import { useEffect, useState } from "react";
import Link from "next/link";
import { api, ApiError } from "@/lib/api";
export function AccountForm({ onSignedIn }: { onSignedIn?: () => void }) {
  const [email, setEmail] = useState(""),
    [password, setPassword] = useState(""),
    [user, setUser] = useState(""),
    [mode, setMode] = useState("login"),
    [error, setError] = useState(""),
    [busy, setBusy] = useState(false);
  useEffect(() => {
    api<{ email: string }>("/auth/me")
      .then((data) => setUser(data.email))
      .catch((e) => {
        if (!(e instanceof ApiError && e.status === 401)) setError(e.message);
      });
  }, []);
  async function submit(e: React.FormEvent) {
    e.preventDefault();
    setBusy(true);
    setError("");
    try {
      const data = await api<{ email: string }>("/auth/" + mode, {
        method: "POST",
        body: JSON.stringify({ email, password }),
      });
      setUser(data.email);
      setPassword("");
      onSignedIn?.();
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setBusy(false);
    }
  }
  async function logout() {
    try {
      await api("/auth/logout", { method: "POST" });
      setUser("");
    } catch (e) {
      setError((e as Error).message);
    }
  }
  return (
    <section className="account" aria-label="Account">
      <h1>
        {user
          ? "Your account"
          : mode === "register"
            ? "Create an account"
            : "Welcome back"}
      </h1>
      {user ? (
        <div className="panel">
          <p>{user}</p>
          <div className="controls">
            <Link href="/">Open studio</Link>
            <button onClick={logout}>Sign out</button>
          </div>
        </div>
      ) : (
        <form className="panel" onSubmit={submit}>
          <label>
            Email{" "}
            <input
              required
              type="email"
              autoComplete="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
            />
          </label>
          <label>
            Password{" "}
            <input
              required
              minLength={10}
              maxLength={128}
              type="password"
              autoComplete={
                mode === "register" ? "new-password" : "current-password"
              }
              value={password}
              onChange={(e) => setPassword(e.target.value)}
            />
          </label>
          <div className="controls">
            <button
              type="button"
              onClick={() =>
                setMode(mode === "register" ? "login" : "register")
              }
            >
              {mode === "register"
                ? "Use existing account"
                : "Create an account"}
            </button>
            <button className="primary" disabled={busy}>
              {mode === "register" ? "Register" : "Sign in"}
            </button>
          </div>
        </form>
      )}
      {error && <p role="alert">{error}</p>}
    </section>
  );
}
