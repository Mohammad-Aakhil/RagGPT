import { Link, useNavigate } from "react-router-dom";
import { useState } from "react";
import { getStoredUserEmail, isAuthenticated, logout } from "../lib/auth";
import { loginUser, registerUser } from "../lib/api";

function AuthFormCard({ mode = "login" }) {
  const navigate = useNavigate();
  const [email, setEmail] = useState(getStoredUserEmail());
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [message, setMessage] = useState("");
  const [isSubmitting, setIsSubmitting] = useState(false);
  const isLogin = mode === "login";
  const isLoggedIn = isAuthenticated();
  const currentEmail = getStoredUserEmail();

  const handleSubmit = async () => {
    try {
      setError("");
      setMessage("");
      setIsSubmitting(true);

      if (isLogin) {
        await loginUser(email, password);
        setMessage("Signed in successfully.");
      } else {
        await registerUser(email, password);
        setMessage("Account created successfully.");
      }

      setPassword("");
      navigate("/dashboard");
    } catch (submitError) {
      setError(submitError.message || (isLogin ? "Login failed." : "Registration failed."));
    } finally {
      setIsSubmitting(false);
    }
  };

  const handleLogout = () => {
    logout();
    setMessage("Signed out successfully.");
    setError("");
    setPassword("");
  };

  return (
    <div className="w-full max-w-md bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-2xl p-6 shadow-sm space-y-5">
      <div className="text-center">
        <div className="mx-auto mb-4 size-14 rounded-full bg-primary/10 text-primary flex items-center justify-center">
          <span className="material-symbols-outlined text-3xl">{isLogin ? "login" : "person_add"}</span>
        </div>
        <h1 className="text-2xl font-bold">{isLogin ? "Sign In" : "Create Account"}</h1>
        <p className="text-sm text-slate-500 dark:text-slate-400 mt-2">
          {isLogin
            ? "Use your account to access the protected document routes."
            : "Create a simple account to start using the app."}
        </p>
      </div>

      {isLoggedIn && (
        <div className="rounded-lg bg-slate-50 dark:bg-slate-800/70 px-4 py-3 text-sm text-slate-600 dark:text-slate-300 space-y-3">
          <p>Signed in as {currentEmail || "current user"}.</p>
          <div className="flex gap-3">
            <button
              className="flex-1 rounded-lg bg-primary hover:bg-primary/90 text-white font-semibold py-2 px-3 transition-colors"
              onClick={() => navigate("/dashboard")}
            >
              Go to Dashboard
            </button>
            <button
              className="flex-1 rounded-lg border border-red-300 text-red-600 hover:bg-red-50 dark:hover:bg-red-950/20 font-semibold py-2 px-3 transition-colors"
              onClick={handleLogout}
            >
              Sign Out
            </button>
          </div>
        </div>
      )}

      <label className="flex flex-col gap-2">
        <span className="text-sm font-semibold text-slate-700 dark:text-slate-300">Email</span>
        <input
          className="form-input w-full rounded-lg border border-slate-200 dark:border-slate-700 bg-slate-50 dark:bg-slate-800 px-4 py-3 text-slate-900 dark:text-white focus:border-primary focus:ring-2 focus:ring-primary/20 transition-all placeholder:text-slate-400"
          onChange={(event) => setEmail(event.target.value)}
          placeholder="you@example.com"
          type="email"
          value={email}
        />
      </label>

      <label className="flex flex-col gap-2">
        <span className="text-sm font-semibold text-slate-700 dark:text-slate-300">Password</span>
        <input
          className="form-input w-full rounded-lg border border-slate-200 dark:border-slate-700 bg-slate-50 dark:bg-slate-800 px-4 py-3 text-slate-900 dark:text-white focus:border-primary focus:ring-2 focus:ring-primary/20 transition-all placeholder:text-slate-400"
          onChange={(event) => setPassword(event.target.value)}
          placeholder="Minimum 6 characters"
          type="password"
          value={password}
        />
      </label>

      {message && <p className="text-sm text-emerald-600">{message}</p>}
      {error && <p className="text-sm text-red-500">{error}</p>}

      <button
        className="w-full rounded-lg bg-primary hover:bg-primary/90 text-white font-semibold py-3 px-4 transition-colors disabled:opacity-50"
        disabled={isSubmitting || !email.trim() || password.length < 6}
        onClick={handleSubmit}
      >
        {isLogin ? "Sign In" : "Create Account"}
      </button>

      <p className="text-sm text-center text-slate-500 dark:text-slate-400">
        {isLogin ? "Need an account?" : "Already have an account?"}{" "}
        <Link className="text-primary font-semibold hover:underline" to={isLogin ? "/signup" : "/login"}>
          {isLogin ? "Sign up" : "Sign in"}
        </Link>
      </p>
    </div>
  );
}

export default AuthFormCard;
