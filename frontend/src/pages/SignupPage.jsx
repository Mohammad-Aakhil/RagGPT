import { useNavigate } from "react-router-dom";
import AuthFormCard from "../components/AuthFormCard.jsx";

function SignupPage() {
  const navigate = useNavigate();

  return (
    <div
      className="font-display bg-background-light dark:bg-background-dark text-slate-900 dark:text-slate-100 min-h-screen"
      style={{ minHeight: "max(884px, 100dvh)" }}
    >
      <header className="sticky top-0 z-10 flex items-center bg-white/80 dark:bg-slate-900/80 backdrop-blur-md border-b border-slate-200 dark:border-slate-800 p-4">
        <button
          className="flex size-10 items-center justify-center rounded-full hover:bg-slate-100 dark:hover:bg-slate-800 transition-colors"
          onClick={() => navigate("/")}
        >
          <span className="material-symbols-outlined text-slate-600 dark:text-slate-400">arrow_back</span>
        </button>
        <h1 className="ml-2 text-xl font-bold tracking-tight">myGPT Signup</h1>
      </header>

      <main className="min-h-[calc(100vh-73px)] flex items-center justify-center px-4 py-10">
        <AuthFormCard mode="signup" />
      </main>
    </div>
  );
}

export default SignupPage;
