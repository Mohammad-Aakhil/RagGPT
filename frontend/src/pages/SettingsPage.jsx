import { Link, useNavigate } from "react-router-dom";
import { getStoredUserEmail, isAuthenticated, logout } from "../lib/auth";

function SettingsPage() {
  const navigate = useNavigate();
  const isLoggedIn = isAuthenticated();
  const currentEmail = getStoredUserEmail();

  const handleLogout = () => {
    logout();
    navigate("/login");
  };

  return (
    <div
      className="font-display bg-background-light dark:bg-background-dark text-slate-900 dark:text-slate-100 antialiased"
      style={{ minHeight: "max(884px, 100dvh)" }}
    >
      <div className="relative flex min-h-screen w-full flex-col overflow-x-hidden">
        <header className="sticky top-0 z-10 flex items-center bg-white dark:bg-slate-900 border-b border-slate-200 dark:border-slate-800 p-4">
          <button
            className="flex size-10 items-center justify-center rounded-full hover:bg-slate-100 dark:hover:bg-slate-800 transition-colors"
            onClick={() => navigate("/dashboard")}
          >
            <span className="material-symbols-outlined text-slate-600 dark:text-slate-400">arrow_back</span>
          </button>
          <h1 className="ml-2 text-xl font-bold leading-tight tracking-tight">Settings</h1>
          <div className="ml-auto">
            <span className="text-xs font-medium text-slate-400 px-2 py-1 bg-slate-100 dark:bg-slate-800 rounded">
              SQLite-backed docs
            </span>
          </div>
        </header>

        <main className="flex-1 flex flex-col max-w-2xl mx-auto w-full p-4 space-y-8 pb-32">
          <section className="space-y-4">
            <div className="flex items-center gap-2">
              <span className="material-symbols-outlined text-primary text-xl">lock</span>
              <h2 className="text-sm font-bold uppercase tracking-wider text-slate-500">Authentication</h2>
            </div>

            <div className="bg-white dark:bg-slate-900 rounded-xl border border-slate-200 dark:border-slate-800 p-5 shadow-sm space-y-4">
              <div className="rounded-lg bg-slate-50 dark:bg-slate-800/70 px-4 py-3 text-sm text-slate-600 dark:text-slate-300">
                {isLoggedIn
                  ? `Signed in as ${currentEmail || "current user"}.`
                  : "Use the dedicated login or signup pages to access the protected document routes."}
              </div>

              {!isLoggedIn && (
                <div className="flex flex-col sm:flex-row gap-3">
                  <Link
                    className="flex-1 rounded-lg bg-primary hover:bg-primary/90 text-white font-semibold py-3 px-4 transition-colors text-center"
                    to="/login"
                  >
                    Open Login Page
                  </Link>
                  <Link
                    className="flex-1 rounded-lg border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-900 hover:bg-slate-50 dark:hover:bg-slate-800 font-semibold py-3 px-4 transition-colors text-center"
                    to="/signup"
                  >
                    Open Signup Page
                  </Link>
                </div>
              )}

              {isLoggedIn && (
                <button
                  className="w-full rounded-lg border border-red-300 text-red-600 hover:bg-red-50 dark:hover:bg-red-950/20 font-semibold py-3 px-4 transition-colors"
                  onClick={handleLogout}
                >
                  Sign Out
                </button>
              )}
            </div>
          </section>

          <section className="space-y-4">
            <div className="flex items-center gap-2">
              <span className="material-symbols-outlined text-primary text-xl">database</span>
              <h2 className="text-sm font-bold uppercase tracking-wider text-slate-500">Document Storage</h2>
            </div>
            <div className="bg-white dark:bg-slate-900 rounded-xl border border-slate-200 dark:border-slate-800 p-4 shadow-sm space-y-2 text-sm text-slate-600 dark:text-slate-300">
              <p>The frontend no longer treats browser cache as the source of truth for your uploaded document list.</p>
              <p>Dashboard, upload, and chat pages now fetch document metadata from the backend `/documents` endpoint, which is backed by SQLite.</p>
              <p>Browser cache can still be used later for small UI enhancements, but the document inventory now comes from persistent backend storage.</p>
            </div>
          </section>

          <section className="space-y-4">
            <div className="flex items-center gap-2">
              <span className="material-symbols-outlined text-primary text-xl">psychology</span>
              <h2 className="text-sm font-bold uppercase tracking-wider text-slate-500">Model Preferences</h2>
            </div>
            <div className="bg-white dark:bg-slate-900 rounded-xl border border-slate-200 dark:border-slate-800 p-4 shadow-sm">
              <p className="text-sm text-slate-600 dark:text-slate-300">
                OpenRouter model configuration is still managed on the backend through environment variables. This page currently focuses on authentication and data-source cleanup.
              </p>
            </div>
          </section>
        </main>

        <nav className="fixed bottom-0 left-0 right-0 z-20 border-t border-slate-200 dark:border-slate-800 bg-white/80 dark:bg-slate-900/80 backdrop-blur-md px-4 pb-6 pt-2">
          <div className="flex gap-2 max-w-2xl mx-auto">
            <a
              className="flex flex-1 flex-col items-center justify-center gap-1 text-slate-500 dark:text-slate-400 hover:text-primary transition-colors py-1"
              href="/chat-interface"
            >
              <span className="material-symbols-outlined">chat_bubble</span>
              <p className="text-[10px] font-bold uppercase tracking-tighter">Chat</p>
            </a>
            <a
              className="flex flex-1 flex-col items-center justify-center gap-1 text-slate-500 dark:text-slate-400 hover:text-primary transition-colors py-1"
              href="/upload-documents"
            >
              <span className="material-symbols-outlined">description</span>
              <p className="text-[10px] font-bold uppercase tracking-tighter">Docs</p>
            </a>
            <a className="flex flex-1 flex-col items-center justify-center gap-1 text-primary py-1" href="/settings">
              <span className="material-symbols-outlined" style={{ fontVariationSettings: "'FILL' 1" }}>
                settings
              </span>
              <p className="text-[10px] font-bold uppercase tracking-tighter">Settings</p>
            </a>
          </div>
        </nav>
      </div>
    </div>
  );
}

export default SettingsPage;
