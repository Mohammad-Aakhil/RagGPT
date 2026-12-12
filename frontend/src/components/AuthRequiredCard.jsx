import { useNavigate } from "react-router-dom";

function AuthRequiredCard({ message = "Sign in to continue." }) {
  const navigate = useNavigate();

  return (
    <div className="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-2xl p-8 shadow-sm text-center">
      <div className="mx-auto mb-4 size-14 rounded-full bg-primary/10 text-primary flex items-center justify-center">
        <span className="material-symbols-outlined text-3xl">lock</span>
      </div>
      <h3 className="text-xl font-bold mb-2">Authentication Required</h3>
      <p className="text-sm text-slate-500 dark:text-slate-400 max-w-md mx-auto mb-6">{message}</p>
      <button
        className="bg-primary hover:bg-primary/90 text-white font-semibold px-6 py-3 rounded-lg transition-colors"
        onClick={() => navigate("/login")}
      >
        Open Login
      </button>
    </div>
  );
}

export default AuthRequiredCard;
