import { useNavigate } from "react-router-dom";

function LandingPage() {
  const navigate = useNavigate();

  return (
    <div
      className="bg-background-light dark:bg-background-dark text-slate-900 dark:text-slate-100 font-display"
      style={{ minHeight: "max(884px, 100dvh)" }}
    >
      <nav className="sticky top-0 z-50 w-full border-b border-slate-200 dark:border-slate-800 bg-white/80 dark:bg-background-dark/80 backdrop-blur-md">
        <div className="max-w-7xl mx-auto px-4 h-16 flex items-center justify-between">
          <div className="flex items-center gap-2">
            <div className="w-8 h-8 bg-primary rounded-lg flex items-center justify-center text-white">
              <span className="material-symbols-outlined text-xl">auto_awesome</span>
            </div>
            <h2 className="text-slate-900 dark:text-white text-xl font-bold tracking-tight">myGPT</h2>
          </div>
          <div className="flex items-center gap-6">
            <a
              className="hidden md:block text-slate-600 dark:text-slate-400 text-sm font-medium hover:text-primary transition-colors"
              href="#"
            >
              Pricing
            </a>
            <a
              className="hidden md:block text-slate-600 dark:text-slate-400 text-sm font-medium hover:text-primary transition-colors"
              href="#"
            >
              Docs
            </a>
            <button
              className="bg-primary hover:bg-primary/90 text-white text-sm font-semibold py-2 px-5 rounded-lg transition-all shadow-sm shadow-primary/20"
              onClick={() => navigate("/dashboard")}
            >
              Get Started
            </button>
          </div>
        </div>
      </nav>

      <header className="relative overflow-hidden pt-16 pb-20 md:pt-24 md:pb-32">
        <div className="absolute inset-0 -z-10 bg-[radial-gradient(45%_40%_at_50%_50%,rgba(60,131,246,0.08)_0%,rgba(255,255,255,0)_100%)]" />
        <div className="max-w-7xl mx-auto px-4 text-center">
          <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-primary/10 border border-primary/20 text-primary text-xs font-bold uppercase tracking-wider mb-6">
            <span className="relative flex h-2 w-2">
              <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-primary opacity-75" />
              <span className="relative inline-flex rounded-full h-2 w-2 bg-primary" />
            </span>
            Now Powered by GPT-4o
          </div>
          <h1 className="text-slate-900 dark:text-white text-4xl md:text-6xl lg:text-7xl font-extrabold tracking-tight leading-[1.1] mb-6">
            Chat with Your Documents <br className="hidden md:block" />{" "}
            <span className="text-primary">Using AI</span>
          </h1>
          <p className="text-slate-600 dark:text-slate-400 text-lg md:text-xl max-w-2xl mx-auto mb-10 leading-relaxed">
            The smartest way to interact with your personal knowledge base. Upload PDFs, ask questions, and get
            cited answers in seconds.
          </p>
          <div className="flex flex-col sm:flex-row items-center justify-center gap-4">
            <button
              className="w-full sm:w-auto min-w-[180px] bg-primary hover:bg-primary/90 text-white text-base font-bold py-4 px-8 rounded-xl transition-all shadow-lg shadow-primary/25"
              onClick={() => navigate("/dashboard")}
            >
              Get Started Free
            </button>
            <button className="w-full sm:w-auto min-w-[180px] bg-white dark:bg-slate-800 border border-slate-200 dark:border-slate-700 hover:bg-slate-50 dark:hover:bg-slate-700 text-slate-700 dark:text-slate-200 text-base font-bold py-4 px-8 rounded-xl transition-all">
              View Demo
            </button>
          </div>

          <div className="mt-16 relative max-w-5xl mx-auto">
            <div className="rounded-xl overflow-hidden border border-slate-200 dark:border-slate-800 shadow-2xl">
              <div className="bg-slate-50 dark:bg-slate-900 h-10 border-b border-slate-200 dark:border-slate-800 flex items-center px-4 gap-2">
                <div className="w-3 h-3 rounded-full bg-red-400" />
                <div className="w-3 h-3 rounded-full bg-amber-400" />
                <div className="w-3 h-3 rounded-full bg-emerald-400" />
              </div>
              <div className="bg-white dark:bg-background-dark aspect-video flex items-center justify-center overflow-hidden">
                <div
                  className="w-full h-full bg-gradient-to-br from-slate-50 to-blue-50 dark:from-slate-900 dark:to-slate-950 p-8"
                  data-alt="Screenshot showing the AI chat interface with a document on the side"
                >
                  <div className="flex gap-6 h-full">
                    <div className="flex-1 bg-white dark:bg-slate-800 rounded-lg shadow-sm border border-slate-100 dark:border-slate-700 p-4">
                      <div className="space-y-3">
                        <div className="h-4 w-3/4 bg-slate-100 dark:bg-slate-700 rounded" />
                        <div className="h-4 w-1/2 bg-slate-100 dark:bg-slate-700 rounded" />
                        <div className="h-4 w-5/6 bg-slate-100 dark:bg-slate-700 rounded" />
                      </div>
                    </div>
                    <div className="w-1/3 space-y-4">
                      <div className="h-12 w-full bg-primary/10 rounded-lg border border-primary/20 flex items-center px-3">
                        <div className="h-4 w-2/3 bg-primary/30 rounded" />
                      </div>
                      <div className="h-24 w-full bg-slate-100 dark:bg-slate-700 rounded-lg" />
                      <div className="h-12 w-full bg-slate-100 dark:bg-slate-700 rounded-lg" />
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </header>

      <section className="py-20 bg-white dark:bg-background-dark">
        <div className="max-w-7xl mx-auto px-4">
          <div className="text-center mb-16">
            <h2 className="text-slate-900 dark:text-white text-3xl md:text-4xl font-extrabold tracking-tight mb-4">
              Experience the Power of Your Knowledge
            </h2>
            <p className="text-slate-600 dark:text-slate-400 text-lg max-w-2xl mx-auto">
              Upload, process, and query your documents with ease using state-of-the-art retrieval technology.
            </p>
          </div>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-8">
            <div className="group p-8 rounded-2xl bg-slate-50 dark:bg-slate-900/50 border border-slate-100 dark:border-slate-800 hover:border-primary/30 dark:hover:border-primary/30 transition-all hover:shadow-xl hover:shadow-primary/5">
              <div className="w-12 h-12 bg-white dark:bg-slate-800 rounded-xl shadow-sm flex items-center justify-center text-primary mb-6 group-hover:scale-110 transition-transform">
                <span className="material-symbols-outlined text-3xl">picture_as_pdf</span>
              </div>
              <h3 className="text-slate-900 dark:text-white text-xl font-bold mb-3">Upload PDFs</h3>
              <p className="text-slate-600 dark:text-slate-400 leading-relaxed">
                Seamlessly ingest your documents and start chatting instantly. We support multi-page complex PDFs.
              </p>
            </div>
            <div className="group p-8 rounded-2xl bg-slate-50 dark:bg-slate-900/50 border border-slate-100 dark:border-slate-800 hover:border-primary/30 dark:hover:border-primary/30 transition-all hover:shadow-xl hover:shadow-primary/5">
              <div className="w-12 h-12 bg-white dark:bg-slate-800 rounded-xl shadow-sm flex items-center justify-center text-primary mb-6 group-hover:scale-110 transition-transform">
                <span className="material-symbols-outlined text-3xl">shield_lock</span>
              </div>
              <h3 className="text-slate-900 dark:text-white text-xl font-bold mb-3">Secure AI Answers</h3>
              <p className="text-slate-600 dark:text-slate-400 leading-relaxed">
                Privacy-first data handling ensuring your knowledge remains yours. Your data is encrypted and never
                sold.
              </p>
            </div>
            <div className="group p-8 rounded-2xl bg-slate-50 dark:bg-slate-900/50 border border-slate-100 dark:border-slate-800 hover:border-primary/30 dark:hover:border-primary/30 transition-all hover:shadow-xl hover:shadow-primary/5">
              <div className="w-12 h-12 bg-white dark:bg-slate-800 rounded-xl shadow-sm flex items-center justify-center text-primary mb-6 group-hover:scale-110 transition-transform">
                <span className="material-symbols-outlined text-3xl">bolt</span>
              </div>
              <h3 className="text-slate-900 dark:text-white text-xl font-bold mb-3">Fast Retrieval</h3>
              <p className="text-slate-600 dark:text-slate-400 leading-relaxed">
                Instant responses from your entire personal library. Advanced semantic search finds exactly what you
                need.
              </p>
            </div>
            <div className="group p-8 rounded-2xl bg-slate-50 dark:bg-slate-900/50 border border-slate-100 dark:border-slate-800 hover:border-primary/30 dark:hover:border-primary/30 transition-all hover:shadow-xl hover:shadow-primary/5">
              <div className="w-12 h-12 bg-white dark:bg-slate-800 rounded-xl shadow-sm flex items-center justify-center text-primary mb-6 group-hover:scale-110 transition-transform">
                <span className="material-symbols-outlined text-3xl">hub</span>
              </div>
              <h3 className="text-slate-900 dark:text-white text-xl font-bold mb-3">OpenRouter Powered</h3>
              <p className="text-slate-600 dark:text-slate-400 leading-relaxed">
                Leveraging the world&apos;s most advanced LLMs via OpenRouter for the highest accuracy and reasoning.
              </p>
            </div>
          </div>
        </div>
      </section>

      <section className="py-20 relative overflow-hidden">
        <div className="absolute inset-0 bg-primary -z-10" />
        <div className="absolute inset-0 bg-[url('https://www.transparenttextures.com/patterns/cubes.png')] opacity-10 -z-10" />
        <div className="max-w-4xl mx-auto px-4 text-center">
          <h2 className="text-white text-3xl md:text-5xl font-extrabold tracking-tight mb-6">
            Ready to transform your library?
          </h2>
          <p className="text-white/80 text-lg md:text-xl mb-10 max-w-2xl mx-auto">
            Join thousands of researchers, students, and professionals using myGPT to unlock their data.
          </p>
          <div className="flex justify-center">
            <button
              className="bg-white text-primary hover:bg-slate-50 text-lg font-bold py-4 px-10 rounded-xl transition-all shadow-xl shadow-black/10"
              onClick={() => navigate("/dashboard")}
            >
              Get Started Now &mdash; It&apos;s Free
            </button>
          </div>
        </div>
      </section>

      <footer className="bg-white dark:bg-background-dark border-t border-slate-200 dark:border-slate-800 pt-16 pb-8">
        <div className="max-w-7xl mx-auto px-4">
          <div className="grid grid-cols-2 md:grid-cols-4 lg:grid-cols-5 gap-8 mb-16">
            <div className="col-span-2 lg:col-span-2">
              <div className="flex items-center gap-2 mb-4">
                <div className="w-6 h-6 bg-primary rounded flex items-center justify-center text-white">
                  <span className="material-symbols-outlined text-sm">auto_awesome</span>
                </div>
                <h2 className="text-slate-900 dark:text-white text-lg font-bold tracking-tight">myGPT</h2>
              </div>
              <p className="text-slate-500 dark:text-slate-400 max-w-xs mb-6">
                Your personal AI librarian that knows everything you&apos;ve ever read.
              </p>
              <div className="flex gap-4">
                <a className="text-slate-400 hover:text-primary transition-colors" href="#">
                  <span className="material-symbols-outlined">share</span>
                </a>
                <a className="text-slate-400 hover:text-primary transition-colors" href="#">
                  <span className="material-symbols-outlined">language</span>
                </a>
                <a className="text-slate-400 hover:text-primary transition-colors" href="#">
                  <span className="material-symbols-outlined">alternate_email</span>
                </a>
              </div>
            </div>
            <div>
              <h4 className="text-slate-900 dark:text-white font-bold mb-4">Product</h4>
              <ul className="space-y-2">
                <li>
                  <a className="text-slate-500 dark:text-slate-400 hover:text-primary text-sm transition-colors" href="#">
                    Features
                  </a>
                </li>
                <li>
                  <a className="text-slate-500 dark:text-slate-400 hover:text-primary text-sm transition-colors" href="#">
                    Pricing
                  </a>
                </li>
                <li>
                  <a className="text-slate-500 dark:text-slate-400 hover:text-primary text-sm transition-colors" href="#">
                    API
                  </a>
                </li>
              </ul>
            </div>
            <div>
              <h4 className="text-slate-900 dark:text-white font-bold mb-4">Support</h4>
              <ul className="space-y-2">
                <li>
                  <a className="text-slate-500 dark:text-slate-400 hover:text-primary text-sm transition-colors" href="#">
                    Help Center
                  </a>
                </li>
                <li>
                  <a className="text-slate-500 dark:text-slate-400 hover:text-primary text-sm transition-colors" href="#">
                    Contact Us
                  </a>
                </li>
                <li>
                  <a className="text-slate-500 dark:text-slate-400 hover:text-primary text-sm transition-colors" href="#">
                    Status
                  </a>
                </li>
              </ul>
            </div>
            <div>
              <h4 className="text-slate-900 dark:text-white font-bold mb-4">Legal</h4>
              <ul className="space-y-2">
                <li>
                  <a className="text-slate-500 dark:text-slate-400 hover:text-primary text-sm transition-colors" href="#">
                    Terms
                  </a>
                </li>
                <li>
                  <a className="text-slate-500 dark:text-slate-400 hover:text-primary text-sm transition-colors" href="#">
                    Privacy
                  </a>
                </li>
                <li>
                  <a className="text-slate-500 dark:text-slate-400 hover:text-primary text-sm transition-colors" href="#">
                    Cookie Policy
                  </a>
                </li>
              </ul>
            </div>
          </div>
          <div className="pt-8 border-t border-slate-100 dark:border-slate-800 flex flex-col md:flex-row items-center justify-between gap-4">
            <p className="text-slate-400 text-sm">&copy; 2024 myGPT Assistant. Built for high-performance retrieval.</p>
            <div className="flex items-center gap-6">
              <span className="flex items-center gap-1 text-slate-400 text-xs">
                <span className="material-symbols-outlined text-xs text-green-500">check_circle</span>
                All systems operational
              </span>
            </div>
          </div>
        </div>
      </footer>
    </div>
  );
}

export default LandingPage;
