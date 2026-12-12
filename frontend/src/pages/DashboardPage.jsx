import { useEffect, useMemo, useState } from "react";
import { useNavigate } from "react-router-dom";
import AuthRequiredCard from "../components/AuthRequiredCard.jsx";
import { formatFileSize, formatRelativeTimeFromIso, normalizeDocuments } from "../lib/documents";
import { getDocuments } from "../lib/api";
import { getStoredUserEmail, isAuthenticated } from "../lib/auth";

function DashboardPage() {
  const navigate = useNavigate();
  const [documents, setDocuments] = useState([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState("");
  const isLoggedIn = isAuthenticated();
  const storedEmail = getStoredUserEmail();

  useEffect(() => {
    if (!isLoggedIn) {
      setDocuments([]);
      setIsLoading(false);
      return;
    }

    let isMounted = true;

    async function loadDocuments() {
      try {
        setError("");
        setIsLoading(true);
        const payload = await getDocuments();
        if (!isMounted) return;
        setDocuments(normalizeDocuments(payload));
      } catch (loadError) {
        if (!isMounted) return;
        setError(loadError.message || "Failed to load documents.");
      } finally {
        if (isMounted) {
          setIsLoading(false);
        }
      }
    }

    loadDocuments();

    return () => {
      isMounted = false;
    };
  }, [isLoggedIn]);

  const totalStorageBytes = useMemo(
    () => documents.reduce((sum, file) => sum + (Number(file.sizeBytes) || 0), 0),
    [documents],
  );
  const totalDocs = documents.length;

  return (
    <div
      className="bg-background-light dark:bg-background-dark font-display text-slate-900 dark:text-slate-100 min-h-screen"
      style={{ minHeight: "max(884px, 100dvh)" }}
    >
      <div aria-modal="true" className="fixed inset-0 z-50 overflow-hidden hidden" id="sidebar" role="dialog">
        <div className="absolute inset-0 bg-slate-900/50 backdrop-blur-sm" />
        <div className="fixed inset-y-0 left-0 flex max-w-full">
          <div className="w-80 bg-white dark:bg-background-dark shadow-xl flex flex-col h-full">
            <div className="p-6 flex items-center justify-between border-b border-slate-100 dark:border-slate-800">
              <div className="flex items-center gap-2">
                <div className="size-8 bg-primary rounded-lg flex items-center justify-center text-white">
                  <span className="material-symbols-outlined">bolt</span>
                </div>
                <span className="text-xl font-bold tracking-tight">myGPT</span>
              </div>
              <button className="text-slate-400 hover:text-slate-600">
                <span className="material-symbols-outlined">close</span>
              </button>
            </div>
            <nav className="flex-1 px-4 py-6 space-y-2">
              <a className="flex items-center gap-3 px-4 py-3 rounded-xl active-nav font-semibold transition-colors" href="/dashboard">
                <span className="material-symbols-outlined">dashboard</span>
                Dashboard
              </a>
              <a
                className="flex items-center gap-3 px-4 py-3 rounded-xl text-slate-600 dark:text-slate-400 hover:bg-slate-50 dark:hover:bg-slate-800 font-medium transition-colors"
                href="/upload-documents"
              >
                <span className="material-symbols-outlined">cloud_upload</span>
                Upload Documents
              </a>
              <a
                className="flex items-center gap-3 px-4 py-3 rounded-xl text-slate-600 dark:text-slate-400 hover:bg-slate-50 dark:hover:bg-slate-800 font-medium transition-colors"
                href="/chat-interface"
              >
                <span className="material-symbols-outlined">chat_bubble</span>
                Chat
              </a>
              <a
                className="flex items-center gap-3 px-4 py-3 rounded-xl text-slate-600 dark:text-slate-400 hover:bg-slate-50 dark:hover:bg-slate-800 font-medium transition-colors"
                href="/settings"
              >
                <span className="material-symbols-outlined">settings</span>
                Settings
              </a>
            </nav>
            <div className="p-4 border-t border-slate-100 dark:border-slate-800 mt-auto">
              <div className="flex items-center gap-3 p-2">
                <div className="size-10 rounded-full bg-primary/20 flex items-center justify-center text-primary font-bold">
                  JD
                </div>
                <div className="flex-1 overflow-hidden">
                  <p className="text-sm font-semibold truncate">John Doe</p>
                  <p className="text-xs text-slate-500 truncate">Pro Account</p>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <div className="flex flex-col min-h-screen">
        <header className="sticky top-0 z-30 bg-white/80 dark:bg-background-dark/80 backdrop-blur-md border-b border-slate-100 dark:border-slate-800 px-4 h-16 flex items-center justify-between">
          <div className="flex items-center gap-4">
            <button className="p-2 -ml-2 text-slate-600 dark:text-slate-400">
              <span className="material-symbols-outlined">menu</span>
            </button>
            <h1 className="text-lg font-bold tracking-tight">myGPT</h1>
          </div>
          <div className="flex items-center gap-3">
            <button className="size-9 rounded-full overflow-hidden border-2 border-slate-50 dark:border-slate-800">
              <img
                alt="User profile avatar smiling"
                className="w-full h-full object-cover"
                data-alt="User profile avatar smiling"
                src="https://lh3.googleusercontent.com/aida-public/AB6AXuCzV8Wi4wqD9AJkzDmuP7wDE3eZHipOV8anIWZOPP5HKP1XD4lzSk3cMmV-iL4Jh8Vz7ktukVjHochcZnPOhOtWeCbdzIWqUazAP8DmKkZbukMW5jyh0dftQsexgnk8-rm3MI36uX_UWyXgTWWjIpousO_SnAWlc92G4qEFKBTMaJRub5UGFwaUk3uSkX3Un-SnacQ3bF7V5RS9NjCnfQAEflNurvAaS3-z2ZQzW8PKA5Pxu0JH7CrmgwHt8Jv30u01vBqJL6Kv_kj4"
              />
            </button>
          </div>
        </header>

        <main className="flex-1 overflow-y-auto p-4 md:p-8 max-w-5xl mx-auto w-full space-y-6">
          <div>
            <h2 className="text-2xl font-bold">Welcome back, John</h2>
            <p className="text-slate-500 dark:text-slate-400">
              {storedEmail ? `Signed in as ${storedEmail}. ` : ""}
              Here&apos;s what&apos;s happening with your documents today.
            </p>
          </div>

          {!isLoggedIn && (
            <AuthRequiredCard message="Your document list now comes from the backend SQLite database. Sign in from Settings to view and manage it cleanly." />
          )}

          {isLoggedIn && error && (
            <div className="bg-red-50 text-red-600 border border-red-200 rounded-xl px-4 py-3 text-sm">{error}</div>
          )}

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div className="bg-white dark:bg-slate-900 p-6 rounded-2xl border border-slate-100 dark:border-slate-800 shadow-sm">
              <div className="flex items-center gap-3 mb-4">
                <div className="p-2 bg-primary/10 rounded-lg">
                  <span className="material-symbols-outlined text-primary">description</span>
                </div>
                <span className="font-medium text-slate-600 dark:text-slate-400">Total Documents</span>
              </div>
              <div className="flex items-baseline gap-2">
                <span className="text-4xl font-bold">{totalDocs}</span>
                <span className="text-sm text-emerald-500 font-medium">stored in SQLite</span>
              </div>
            </div>
            <div className="bg-white dark:bg-slate-900 p-6 rounded-2xl border border-slate-100 dark:border-slate-800 shadow-sm">
              <div className="flex items-center gap-3 mb-4">
                <div className="p-2 bg-primary/10 rounded-lg">
                  <span className="material-symbols-outlined text-primary">hard_drive</span>
                </div>
                <span className="font-medium text-slate-600 dark:text-slate-400">Storage Usage</span>
              </div>
              <div className="flex items-center justify-between mb-2">
                <span className="text-2xl font-bold">{formatFileSize(totalStorageBytes)}</span>
                <span className="text-xs font-medium text-slate-500">from database metadata</span>
              </div>
              <div className="w-full bg-slate-100 dark:bg-slate-800 h-2 rounded-full overflow-hidden">
                <div
                  className="bg-primary h-full"
                  style={{ width: `${Math.min(100, totalDocs * 20)}%` }}
                />
              </div>
            </div>
          </div>

          <div className="bg-white dark:bg-slate-900 rounded-2xl border border-slate-100 dark:border-slate-800 shadow-sm overflow-hidden">
            <div className="px-6 py-4 border-b border-slate-50 dark:border-slate-800 flex items-center justify-between">
              <h3 className="font-bold text-lg">Recent Uploads</h3>
              <button className="text-primary text-sm font-semibold hover:underline" onClick={() => navigate("/upload-documents")}>
                View all
              </button>
            </div>
            <div className="divide-y divide-slate-50 dark:divide-slate-800">
              {isLoggedIn && isLoading && (
                <div className="px-6 py-10 text-center text-slate-500 text-sm">Loading documents from the backend...</div>
              )}
              {isLoggedIn && !isLoading && documents.length === 0 && (
                <div className="px-6 py-10 text-center text-slate-500 text-sm">No uploaded PDFs found in the database yet.</div>
              )}
              {documents.slice(0, 5).map((file) => (
                <div className="flex items-center gap-4 px-6 py-4 hover:bg-slate-50 dark:hover:bg-slate-800/50 transition-colors" key={file.id}>
                  <div className="size-10 rounded-lg bg-red-100 text-red-600 flex items-center justify-center">
                    <span className="material-symbols-outlined">{file.icon || "picture_as_pdf"}</span>
                  </div>
                  <div className="flex-1 min-w-0">
                    <p className="font-semibold truncate">{file.name}</p>
                    <p className="text-xs text-slate-500">
                      {formatFileSize(file.sizeBytes)} &bull; {formatRelativeTimeFromIso(file.createdAt)}
                    </p>
                  </div>
                </div>
              ))}
            </div>
          </div>

          <div className="pb-12 md:pb-8">
            <button
              className="w-full bg-primary hover:bg-primary/90 text-white p-4 rounded-2xl flex items-center justify-center gap-3 font-bold text-lg shadow-lg shadow-primary/20 transition-all active:scale-[0.98]"
              onClick={() => navigate("/chat-interface")}
            >
              <span className="material-symbols-outlined">forum</span>
              Start Chatting
            </button>
            <p className="text-center text-sm text-slate-400 mt-4">Ask anything about your uploaded documents</p>
          </div>
        </main>

        <nav className="md:hidden sticky bottom-0 bg-white/90 dark:bg-background-dark/90 backdrop-blur-lg border-t border-slate-100 dark:border-slate-800 px-6 py-3 flex justify-between items-center">
          <a className="flex flex-col items-center gap-1 text-primary" href="/dashboard">
            <span className="material-symbols-outlined font-bold">home</span>
            <span className="text-[10px] font-bold">Home</span>
          </a>
          <a className="flex flex-col items-center gap-1 text-slate-400" href="/upload-documents">
            <span className="material-symbols-outlined">cloud_upload</span>
            <span className="text-[10px] font-bold">Upload</span>
          </a>
          <a className="flex flex-col items-center gap-1 text-slate-400" href="/chat-interface">
            <span className="material-symbols-outlined">chat</span>
            <span className="text-[10px] font-bold">Chat</span>
          </a>
          <a className="flex flex-col items-center gap-1 text-slate-400" href="/settings">
            <span className="material-symbols-outlined">settings</span>
            <span className="text-[10px] font-bold">Settings</span>
          </a>
        </nav>
      </div>
    </div>
  );
}

export default DashboardPage;
