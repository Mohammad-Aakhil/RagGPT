import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { clearChatHistory } from "../lib/api";
import { getStoredUserEmail, isAuthenticated, logout } from "../lib/auth";

function SettingsPage() {
  const navigate = useNavigate();
  const isLoggedIn = isAuthenticated();
  const currentEmail = getStoredUserEmail();

  const [historyStatus, setHistoryStatus] = useState("idle");

  const handleClearHistory = async () => {
    if (!window.confirm("Delete your whole chat history?")) return;
    setHistoryStatus("clearing");
    try {
      await clearChatHistory();
      setHistoryStatus("cleared");
    } catch {
      setHistoryStatus("error");
    }
  };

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
                  : "Sign in or create an account to upload documents and chat with them."}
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
              <span className="material-symbols-outlined text-primary text-xl">history</span>
              <h2 className="text-sm font-bold uppercase tracking-wider text-slate-500">Chat History</h2>
            </div>
            <div className="bg-white dark:bg-slate-900 rounded-xl border border-slate-200 dark:border-slate-800 p-4 shadow-sm space-y-3 text-sm text-slate-600 dark:text-slate-300">
              <p>Your questions and answers are saved to your account so you can pick up where you left off.</p>
              <button
                className="rounded-lg border border-slate-200 dark:border-slate-700 hover:bg-slate-50 dark:hover:bg-slate-800 font-semibold py-2 px-4 transition-colors disabled:opacity-50"
                disabled={!isLoggedIn || historyStatus === "clearing"}
                onClick={handleClearHistory}
              >
                {historyStatus === "clearing" ? "Clearing..." : "Clear chat history"}
              </button>
              {historyStatus === "cleared" && <p className="text-emerald-600 text-xs font-medium">Chat history cleared.</p>}
              {historyStatus === "error" && <p className="text-red-500 text-xs font-medium">Could not clear history. Try again.</p>}
            </div>
          </section>

          <section className="space-y-4">
            <div className="flex items-center gap-2">
              <span className="material-symbols-outlined text-primary text-xl">psychology</span>
              <h2 className="text-sm font-bold uppercase tracking-wider text-slate-500">How Answers Are Produced</h2>
            </div>
            <div className="bg-white dark:bg-slate-900 rounded-xl border border-slate-200 dark:border-slate-800 p-4 shadow-sm space-y-2 text-sm text-slate-600 dark:text-slate-300">
              <p>
                Uploaded files are split into passages and embedded with a local semantic model
                (<code>bge-small-en-v1.5</code>), so questions match by meaning, not just shared words.
              </p>
              <p>
                For each question the most similar passages are retrieved. Passages below a similarity threshold are
                discarded; if none remain, myGPT says it could not find an answer instead of guessing.
              </p>
              <p>
                The language model is instructed to answer only from the retrieved passages and to cite them. Every
                answer lists its sources with file name, page and match score.
              </p>
              <p className="text-xs text-slate-400">
                Models and retrieval settings are configured on the server (see <code>backend/.env.example</code>).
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
