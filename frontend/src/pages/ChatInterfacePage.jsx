import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import AuthRequiredCard from "../components/AuthRequiredCard.jsx";
import { askQuestion, getDocuments } from "../lib/api";
import { normalizeDocuments } from "../lib/documents";
import { isAuthenticated } from "../lib/auth";

function ChatInterfacePage() {
  const navigate = useNavigate();
  const [documents, setDocuments] = useState([]);
  const [selectedUploadId, setSelectedUploadId] = useState("all");
  const [question, setQuestion] = useState("");
  const [isSending, setIsSending] = useState(false);
  const [isLoadingDocuments, setIsLoadingDocuments] = useState(true);
  const [messages, setMessages] = useState([
    {
      role: "assistant",
      text: "Upload a PDF from the Files page, then ask a question here. I will answer using your uploaded document chunks.",
      chunks: [],
    },
  ]);
  const [error, setError] = useState("");
  const isLoggedIn = isAuthenticated();

  useEffect(() => {
    if (!isLoggedIn) {
      setDocuments([]);
      setSelectedUploadId("all");
      setIsLoadingDocuments(false);
      return;
    }

    let isMounted = true;

    async function loadDocuments() {
      try {
        setError("");
        setIsLoadingDocuments(true);
        const payload = await getDocuments();
        if (!isMounted) return;
        const nextDocuments = normalizeDocuments(payload);
        setDocuments(nextDocuments);
        setSelectedUploadId((currentValue) => {
          if (currentValue !== "all" && nextDocuments.some((item) => item.id === currentValue)) {
            return currentValue;
          }
          return nextDocuments[0]?.id ?? "all";
        });
      } catch (loadError) {
        if (!isMounted) return;
        setError(loadError.message || "Failed to load stored documents.");
      } finally {
        if (isMounted) {
          setIsLoadingDocuments(false);
        }
      }
    }

    loadDocuments();

    return () => {
      isMounted = false;
    };
  }, [isLoggedIn]);

  const handleSend = async () => {
    const trimmed = question.trim();
    if (!trimmed || isSending) {
      return;
    }

    setError("");
    setIsSending(true);
    setMessages((previous) => [...previous, { role: "user", text: trimmed }]);
    setQuestion("");

    const selectedDocumentId = selectedUploadId !== "all" ? selectedUploadId : null;

    try {
      const result = await askQuestion(trimmed, selectedDocumentId);
      setMessages((previous) => [
        ...previous,
        {
          role: "assistant",
          text: result.answer || "No response from model.",
          chunks: Array.isArray(result.chunks) ? result.chunks : [],
        },
      ]);
    } catch (chatError) {
      setError(chatError.message || "Failed to fetch chat response.");
    } finally {
      setIsSending(false);
    }
  };

  const handleKeyDown = (event) => {
    if (event.key === "Enter") {
      event.preventDefault();
      handleSend();
    }
  };

  return (
    <div className="bg-background-light dark:bg-background-dark font-display text-slate-900 dark:text-slate-100 min-h-screen flex flex-col">
      <header className="sticky top-0 z-10 flex items-center justify-between border-b border-slate-200 dark:border-slate-800 bg-white/80 dark:bg-background-dark/80 backdrop-blur-md px-4 py-3">
        <div className="flex items-center gap-2 min-w-0">
          <span className="material-symbols-outlined text-primary">description</span>
          <div className="flex flex-col text-left min-w-0">
            <span className="text-xs font-semibold text-slate-500 uppercase tracking-wider">Current Context</span>
            <div className="relative rounded-xl border border-slate-200 dark:border-slate-700 bg-white/80 dark:bg-slate-900/80 px-2 py-1">
              <select
                className="appearance-none bg-transparent text-sm font-bold max-w-[220px] truncate pr-6 border-0 outline-none ring-0 focus:outline-none focus:ring-0 focus:border-0"
                disabled={documents.length === 0 || isLoadingDocuments || !isLoggedIn}
                onChange={(event) => setSelectedUploadId(event.target.value)}
                value={selectedUploadId}
              >
                <option value="all">All uploaded PDFs</option>
                {documents.map((file) => (
                  <option key={file.id} value={file.id}>
                    {file.name}
                  </option>
                ))}
              </select>
              <span className="material-symbols-outlined text-sm text-slate-500 absolute right-2 top-1/2 -translate-y-1/2 pointer-events-none">
                expand_more
              </span>
            </div>
          </div>
        </div>
        <div className="flex items-center gap-3">
          <button
            className="p-2 hover:bg-slate-100 dark:hover:bg-slate-800 rounded-full transition-colors"
            onClick={() => navigate("/upload-documents")}
            title="Manage uploads"
          >
            <span className="material-symbols-outlined">upload_file</span>
          </button>
        </div>
      </header>

      <main className="flex-1 px-4 py-6 max-w-3xl mx-auto w-full flex flex-col gap-8 pb-32">
        {!isLoggedIn && (
          <AuthRequiredCard message="Sign in from Settings before chatting. The document selector now reads directly from the backend SQLite metadata instead of browser cache." />
        )}

        {isLoggedIn && isLoadingDocuments && (
          <div className="text-sm text-slate-500 text-center">Loading document context from the backend...</div>
        )}

        {messages.map((message, index) => {
          if (message.role === "user") {
            return (
              <div className="flex justify-end" key={`user-${index}`}>
                <div className="bg-primary text-white rounded-xl px-5 py-3 shadow-md max-w-[85%]">
                  <p>{message.text}</p>
                </div>
              </div>
            );
          }

          return (
            <div className="flex flex-col gap-3" key={`assistant-${index}`}>
              <div className="flex flex-col gap-4">
                <div className="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-xl p-5 shadow-sm leading-relaxed max-w-[85%]">
                  <p>{message.text}</p>
                </div>
                {Array.isArray(message.chunks) && message.chunks.length > 0 && (
                  <details className="group bg-slate-100 dark:bg-slate-800/50 rounded-lg overflow-hidden border border-slate-200 dark:border-slate-800 max-w-[85%]">
                    <summary className="flex items-center justify-between px-4 py-2 cursor-pointer hover:bg-slate-200 dark:hover:bg-slate-800 transition-colors list-none">
                      <div className="flex items-center gap-2">
                        <span className="material-symbols-outlined text-slate-500 text-sm">menu_book</span>
                        <span className="text-xs font-medium text-slate-600 dark:text-slate-400">
                          View {message.chunks.length} Sources
                        </span>
                      </div>
                      <span className="material-symbols-outlined text-slate-400 group-open:rotate-180 transition-transform text-sm">
                        expand_more
                      </span>
                    </summary>
                    <div className="px-4 py-3 border-t border-slate-200 dark:border-slate-700 space-y-3">
                      {message.chunks.map((chunk, chunkIndex) => (
                        <div className="text-xs" key={`chunk-${chunkIndex}`}>
                          <span className="font-bold text-slate-900 dark:text-white">Source {chunkIndex + 1}:</span>
                          <p className="text-slate-600 dark:text-slate-400 italic">{chunk}</p>
                        </div>
                      ))}
                    </div>
                  </details>
                )}
              </div>
            </div>
          );
        })}

        {isSending && (
          <div className="flex flex-col gap-3 max-w-[85%]">
            <div className="flex items-center gap-2 px-1">
              <div className="flex gap-1">
                <div className="size-1.5 bg-primary/40 rounded-full animate-pulse" />
                <div className="size-1.5 bg-primary/60 rounded-full animate-pulse delay-75" />
                <div className="size-1.5 bg-primary/80 rounded-full animate-pulse delay-150" />
              </div>
              <span className="text-sm italic text-slate-500">myGPT is thinking...</span>
            </div>
          </div>
        )}
      </main>

      <div className="fixed bottom-4 left-0 right-0 z-30 px-4">
        <div className="max-w-3xl mx-auto">
          <div className="flex items-center gap-2 bg-white/90 dark:bg-slate-900/90 backdrop-blur-xl rounded-full px-3 py-2 border border-slate-200 dark:border-slate-700 focus-within:border-primary focus-within:ring-1 focus-within:ring-primary/30 transition-all shadow-2xl">
            <button
              className="flex items-center justify-center text-slate-500 hover:text-primary transition-colors p-1"
              onClick={() => navigate("/upload-documents")}
            >
              <span className="material-symbols-outlined text-lg">attach_file</span>
            </button>
            <input
              className="flex-1 bg-transparent border-none focus:ring-0 text-base py-2 px-1 text-slate-900 dark:text-slate-100 outline-none"
              disabled={!isLoggedIn}
              onChange={(event) => setQuestion(event.target.value)}
              onKeyDown={handleKeyDown}
              placeholder={isLoggedIn ? "Ask anything about your uploaded PDFs..." : "Sign in from Settings to start chatting..."}
              type="text"
              value={question}
            />
            <button
              className="bg-primary hover:bg-primary/90 text-white rounded-full p-2.5 flex items-center justify-center transition-all active:scale-95 shadow-lg shadow-primary/20 disabled:opacity-50 disabled:cursor-not-allowed"
              disabled={isSending || !question.trim() || !isLoggedIn}
              onClick={handleSend}
            >
              <span className="material-symbols-outlined text-base">arrow_upward</span>
            </button>
          </div>
          {error && <p className="text-[11px] text-center mt-2 text-red-500 font-medium">{error}</p>}
        </div>
      </div>
    </div>
  );
}

export default ChatInterfacePage;
