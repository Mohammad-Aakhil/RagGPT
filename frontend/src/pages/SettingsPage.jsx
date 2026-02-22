import { useNavigate } from "react-router-dom";

function SettingsPage() {
  const navigate = useNavigate();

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
              v2.4.0
            </span>
          </div>
        </header>

        <main className="flex-1 flex flex-col max-w-2xl mx-auto w-full p-4 space-y-8 pb-32">
          <section className="space-y-4">
            <div className="flex items-center gap-2">
              <span className="material-symbols-outlined text-primary text-xl">key</span>
              <h2 className="text-sm font-bold uppercase tracking-wider text-slate-500">API Configuration</h2>
            </div>
            <div className="bg-white dark:bg-slate-900 rounded-xl border border-slate-200 dark:border-slate-800 p-4 shadow-sm">
              <label className="flex flex-col gap-2">
                <span className="text-sm font-semibold text-slate-700 dark:text-slate-300">OpenRouter API Key</span>
                <div className="relative flex w-full items-center">
                  <input
                    className="form-input w-full rounded-lg border border-slate-200 dark:border-slate-700 bg-slate-50 dark:bg-slate-800 px-4 py-3 text-slate-900 dark:text-white focus:border-primary focus:ring-2 focus:ring-primary/20 transition-all placeholder:text-slate-400"
                    placeholder="Enter your API key"
                    type="password"
                    value="sk-or-v1-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
                    readOnly
                  />
                  <button className="absolute right-3 flex items-center justify-center text-slate-400 hover:text-slate-600 dark:hover:text-slate-200">
                    <span className="material-symbols-outlined">visibility_off</span>
                  </button>
                </div>
                <p className="text-xs text-slate-500 mt-1">
                  Used to connect to various AI models via OpenRouter. Keys are stored locally.
                </p>
              </label>
            </div>
          </section>

          <section className="space-y-4">
            <div className="flex items-center gap-2">
              <span className="material-symbols-outlined text-primary text-xl">psychology</span>
              <h2 className="text-sm font-bold uppercase tracking-wider text-slate-500">Model Preferences</h2>
            </div>
            <div className="bg-white dark:bg-slate-900 rounded-xl border border-slate-200 dark:border-slate-800 p-4 shadow-sm">
              <div className="flex flex-col gap-2">
                <span className="text-sm font-semibold text-slate-700 dark:text-slate-300">Default AI Model</span>
                <div className="relative">
                  <select
                    className="form-select w-full rounded-lg border border-slate-200 dark:border-slate-700 bg-slate-50 dark:bg-slate-800 px-4 py-3 appearance-none focus:border-primary focus:ring-2 focus:ring-primary/20 transition-all"
                    defaultValue="claude-3.5-sonnet"
                  >
                    <option value="gpt-4o">GPT-4o (Omni)</option>
                    <option value="claude-3.5-sonnet">Claude 3.5 Sonnet</option>
                    <option value="llama-3-70b">Llama 3 70B</option>
                    <option value="gemini-pro">Gemini Pro 1.5</option>
                  </select>
                  <div className="pointer-events-none absolute inset-y-0 right-3 flex items-center">
                    <span className="material-symbols-outlined text-slate-400">expand_more</span>
                  </div>
                </div>
              </div>
            </div>
          </section>

          <section className="space-y-4">
            <div className="flex items-center gap-2">
              <span className="material-symbols-outlined text-primary text-xl">palette</span>
              <h2 className="text-sm font-bold uppercase tracking-wider text-slate-500">Appearance</h2>
            </div>
            <div className="bg-white dark:bg-slate-900 rounded-xl border border-slate-200 dark:border-slate-800 p-4 shadow-sm">
              <div className="flex items-center justify-between">
                <div className="flex flex-col">
                  <span className="text-sm font-semibold text-slate-700 dark:text-slate-300">Dark Mode</span>
                  <span className="text-xs text-slate-500">Current: Light Mode</span>
                </div>
                <button className="relative inline-flex h-6 w-11 flex-shrink-0 cursor-pointer rounded-full border-2 border-transparent bg-slate-200 dark:bg-slate-700 transition-colors duration-200 focus:outline-none focus:ring-2 focus:ring-primary focus:ring-offset-2">
                  <span className="pointer-events-none inline-block h-5 w-5 transform rounded-full bg-white shadow ring-0 transition duration-200 translate-x-0" />
                </button>
              </div>
            </div>
          </section>

          <section className="space-y-4">
            <div className="flex items-center gap-2">
              <span className="material-symbols-outlined text-red-500 text-xl">warning</span>
              <h2 className="text-sm font-bold uppercase tracking-wider text-red-500">Danger Zone</h2>
            </div>
            <div className="bg-red-50/50 dark:bg-red-950/10 rounded-xl border border-red-100 dark:border-red-900/30 p-4 space-y-3">
              <button className="flex w-full items-center justify-center gap-2 rounded-lg border-2 border-red-500/50 py-3 text-sm font-bold text-red-600 dark:text-red-500 hover:bg-red-500 hover:text-white transition-all">
                <span className="material-symbols-outlined text-lg">delete_sweep</span>
                Clear Chat History
              </button>
              <button className="flex w-full items-center justify-center gap-2 rounded-lg border-2 border-red-500/50 py-3 text-sm font-bold text-red-600 dark:text-red-500 hover:bg-red-500 hover:text-white transition-all">
                <span className="material-symbols-outlined text-lg">folder_delete</span>
                Delete All Documents
              </button>
              <p className="text-center text-[10px] text-red-400 dark:text-red-600/70 font-medium px-4">
                This action is permanent and cannot be undone.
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
