import { useEffect, useRef, useState } from "react";
import { useNavigate } from "react-router-dom";
import AuthRequiredCard from "../components/AuthRequiredCard.jsx";
import { deleteDocument, getDocuments, uploadDocument } from "../lib/api";
import { formatFileSize, formatRelativeTimeFromIso, normalizeDocuments } from "../lib/documents";
import { isAuthenticated } from "../lib/auth";

const SUPPORTED_EXTENSIONS = [".pdf", ".txt"];

function UploadDocumentsPage() {
  const navigate = useNavigate();
  const fileInputRef = useRef(null);
  const [rows, setRows] = useState([]);
  const [isUploading, setIsUploading] = useState(false);
  const [uploadPercent, setUploadPercent] = useState(0);
  const [activeFile, setActiveFile] = useState("");
  const [deletingId, setDeletingId] = useState(null);
  const [error, setError] = useState("");
  const [isLoadingRows, setIsLoadingRows] = useState(true);
  const isLoggedIn = isAuthenticated();

  useEffect(() => {
    if (!isLoggedIn) {
      setRows([]);
      setIsLoadingRows(false);
      return;
    }

    let isMounted = true;

    async function loadRows() {
      try {
        setIsLoadingRows(true);
        const payload = await getDocuments();
        if (!isMounted) return;
        setRows(normalizeDocuments(payload));
      } catch (loadError) {
        if (!isMounted) return;
        setError(loadError.message || "Failed to load stored documents.");
      } finally {
        if (isMounted) {
          setIsLoadingRows(false);
        }
      }
    }

    loadRows();

    return () => {
      isMounted = false;
    };
  }, [isLoggedIn]);

  const handleSelectClick = () => {
    fileInputRef.current?.click();
  };

  const handleFileChange = async (event) => {
    const file = event.target.files?.[0];
    event.target.value = "";
    if (!file) return;

    const lowerName = file.name.toLowerCase();
    if (!SUPPORTED_EXTENSIONS.some((extension) => lowerName.endsWith(extension))) {
      setError("Only PDF and plain-text (.txt) files are supported.");
      return;
    }

    setError("");
    setActiveFile(file.name);
    setUploadPercent(25);
    setIsUploading(true);

    try {
      setUploadPercent(65);
      await uploadDocument(file);
      setUploadPercent(100);
      const payload = await getDocuments();
      setRows(normalizeDocuments(payload));
    } catch (uploadError) {
      setError(uploadError.message || "Upload failed.");
    } finally {
      setTimeout(() => {
        setIsUploading(false);
        setUploadPercent(0);
      }, 400);
    }
  };

  const handleDelete = async (row) => {
    if (!window.confirm(`Delete "${row.name}"? Its passages will no longer be used to answer questions.`)) return;
    setError("");
    setDeletingId(row.id);
    try {
      await deleteDocument(row.id);
      setRows((previous) => previous.filter((item) => item.id !== row.id));
    } catch (deleteError) {
      setError(deleteError.message || "Delete failed.");
    } finally {
      setDeletingId(null);
    }
  };

  return (
    <div
      className="bg-background-light dark:bg-background-dark text-slate-900 dark:text-slate-100 min-h-screen flex flex-col"
      style={{ minHeight: "max(884px, 100dvh)" }}
    >
      <header className="sticky top-0 z-10 bg-white/80 dark:bg-background-dark/80 backdrop-blur-md border-b border-slate-200 dark:border-slate-800">
        <div className="max-w-4xl mx-auto px-4 h-16 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <button className="p-2 hover:bg-slate-100 dark:hover:bg-slate-800 rounded-lg transition-colors" onClick={() => navigate("/dashboard")}>
              <span className="material-symbols-outlined text-slate-600 dark:text-slate-400">arrow_back</span>
            </button>
            <h1 className="text-lg font-bold tracking-tight">Knowledge Base</h1>
          </div>
          <div className="flex items-center gap-2">
            <button className="p-2 text-slate-500 hover:text-primary transition-colors">
              <span className="material-symbols-outlined">info</span>
            </button>
          </div>
        </div>
      </header>

      <main className="flex-1 max-w-4xl w-full mx-auto px-4 py-8 space-y-8">
        <div>
          <h2 className="text-2xl font-bold mb-2">Upload Documents</h2>
          <p className="text-slate-600 dark:text-slate-400">
            Add PDF or plain-text files to your knowledge base. Each file is split into passages and indexed for semantic search.
          </p>
        </div>

        {!isLoggedIn && (
          <AuthRequiredCard message="Sign in to upload documents. Your files are private to your account." />
        )}

        <div className="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-xl p-4 shadow-sm">
          <div className="flex items-start gap-3">
            <span className="material-symbols-outlined text-primary mt-0.5">info</span>
            <div>
              <h3 className="text-sm font-bold text-slate-800 dark:text-slate-200 mb-2">Upload Guidelines</h3>
              <ul className="text-sm text-slate-600 dark:text-slate-400 space-y-1">
                <li>Maximum uploads per workspace: 10 files.</li>
                <li>Text-based PDFs only: scanned images without a text layer cannot be read.</li>
                <li>Best results: split very large files into topic-wise smaller ones.</li>
              </ul>
            </div>
          </div>
        </div>

        <div className="relative group">
          <div className="flex flex-col items-center justify-center border-2 border-dashed border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-900/50 rounded-xl px-6 py-12 transition-all hover:border-primary/50 hover:bg-primary/5">
            <div className="w-16 h-16 bg-primary/10 rounded-full flex items-center justify-center mb-4 text-primary">
              <span className="material-symbols-outlined text-4xl">cloud_upload</span>
            </div>
            <div className="text-center space-y-1">
              <p className="text-lg font-semibold">Click to upload or drag and drop</p>
              <p className="text-sm text-slate-500">PDF or TXT (max 20 MB)</p>
            </div>
            <button
              className="mt-6 bg-primary hover:bg-primary/90 text-white font-semibold px-6 py-2 rounded-lg transition-colors"
              disabled={!isLoggedIn}
              onClick={handleSelectClick}
            >
              Select Files
            </button>
            <input
              ref={fileInputRef}
              accept=".pdf,.txt,application/pdf,text/plain"
              className="absolute inset-0 w-full h-full opacity-0 cursor-pointer"
              disabled={!isLoggedIn}
              onChange={handleFileChange}
              type="file"
            />
          </div>
        </div>

        {(isUploading || error) && (
          <div className="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-xl p-4 shadow-sm">
            <div className="flex items-center justify-between mb-2">
              <div className="flex items-center gap-2">
                <span className="material-symbols-outlined text-primary text-sm">upload_file</span>
                <span className="text-sm font-medium">{activeFile || "Upload"}</span>
              </div>
              <span className="text-xs font-bold text-primary">{uploadPercent}%</span>
            </div>
            <div className="w-full bg-slate-100 dark:bg-slate-800 rounded-full h-1.5 overflow-hidden">
              <div className="bg-primary h-full rounded-full transition-all duration-500" style={{ width: `${uploadPercent}%` }} />
            </div>
            {error && <p className="text-red-500 text-xs font-medium mt-3">{error}</p>}
          </div>
        )}

        <div className="space-y-4">
          <div className="flex items-center justify-between px-2">
            <h3 className="font-bold text-slate-800 dark:text-slate-200">Recent Uploads</h3>
            <span className="text-xs text-slate-500 font-medium">{rows.length} Files Stored</span>
          </div>
          <div className="overflow-hidden bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-xl shadow-sm">
            <table className="w-full text-left border-collapse">
              <thead>
                <tr className="bg-slate-50 dark:bg-slate-800/50 text-slate-500 text-xs font-bold uppercase tracking-wider">
                  <th className="px-6 py-4">File Name</th>
                  <th className="px-6 py-4">Status</th>
                  <th className="px-6 py-4 text-right">Action</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100 dark:divide-slate-800">
                {isLoggedIn && isLoadingRows && (
                  <tr>
                    <td className="px-6 py-8 text-center text-sm text-slate-500" colSpan={3}>
                      Loading your documents...
                    </td>
                  </tr>
                )}
                {rows.map((row) => (
                  <tr className="hover:bg-slate-50/50 dark:hover:bg-slate-800/30 transition-colors" key={row.id}>
                    <td className="px-6 py-4">
                      <div className="flex items-center gap-3">
                        <span className="material-symbols-outlined text-slate-400">{row.icon}</span>
                        <div className="min-w-0">
                          <span className="text-sm font-medium block truncate">{row.name}</span>
                          <span className="text-xs text-slate-500">
                            {formatFileSize(row.sizeBytes)} &bull; {formatRelativeTimeFromIso(row.createdAt)}
                          </span>
                        </div>
                      </div>
                    </td>
                    <td className="px-6 py-4">
                      {row.status === "Processed" ? (
                        <span className="inline-flex items-center gap-1.5 px-2.5 py-0.5 rounded-full text-xs font-bold bg-emerald-100 text-emerald-700 dark:bg-emerald-900/30 dark:text-emerald-400">
                          <span className="w-1.5 h-1.5 rounded-full bg-emerald-500" />
                          Processed
                        </span>
                      ) : (
                        <span className="inline-flex items-center gap-1.5 px-2.5 py-0.5 rounded-full text-xs font-bold bg-primary/10 text-primary dark:bg-primary/20">
                          <span className="w-1.5 h-1.5 rounded-full bg-primary animate-pulse" />
                          Processing
                        </span>
                      )}
                    </td>
                    <td className="px-6 py-4 text-right">
                      <button
                        className="inline-flex items-center gap-1 text-xs font-semibold text-red-600 hover:text-red-700 disabled:opacity-50"
                        disabled={deletingId === row.id}
                        onClick={() => handleDelete(row)}
                        title={`Delete ${row.name}`}
                      >
                        <span className="material-symbols-outlined text-base">delete</span>
                        {deletingId === row.id ? "Deleting..." : "Delete"}
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
            {!isLoadingRows && rows.length === 0 && (
              <div className="flex flex-col items-center justify-center py-20 px-6 text-center">
                <div className="w-20 h-20 bg-slate-100 dark:bg-slate-800 rounded-full flex items-center justify-center mb-4">
                  <span className="material-symbols-outlined text-4xl text-slate-400">folder_open</span>
                </div>
                <h4 className="text-lg font-bold mb-1">No documents yet</h4>
                <p className="text-slate-500 max-w-xs mx-auto text-sm">
                  Upload a PDF or text file to start asking questions about it.
                </p>
              </div>
            )}
          </div>
        </div>
      </main>

      <div className="sticky bottom-0 bg-white dark:bg-background-dark border-t border-slate-200 dark:border-slate-800 p-4">
        <div className="max-w-4xl mx-auto flex items-center justify-between gap-4">
          <div className="hidden sm:block">
            <p className="text-sm text-slate-500 italic">{rows.length} file{rows.length === 1 ? "" : "s"} ready for questions</p>
          </div>
          <button
            className="flex-1 sm:flex-none bg-primary hover:bg-primary/90 text-white font-bold h-12 px-8 rounded-lg transition-all shadow-lg shadow-primary/20 flex items-center justify-center gap-2"
            onClick={() => navigate("/chat-interface")}
          >
            <span>Open Chat</span>
            <span className="material-symbols-outlined text-sm">arrow_forward</span>
          </button>
        </div>
      </div>

      <nav className="border-t border-slate-200 dark:border-slate-800 bg-white dark:bg-background-dark px-4 pb-3 pt-2">
        <div className="max-w-4xl mx-auto flex gap-2">
          <a className="flex flex-1 flex-col items-center justify-end gap-1 text-slate-500 dark:text-slate-400" href="/chat-interface">
            <span className="material-symbols-outlined">chat</span>
            <p className="text-[10px] font-medium leading-normal tracking-wide">Chat</p>
          </a>
          <a className="flex flex-1 flex-col items-center justify-end gap-1 text-primary" href="/upload-documents">
            <span className="material-symbols-outlined" style={{ fontVariationSettings: "'FILL' 1" }}>
              folder
            </span>
            <p className="text-[10px] font-medium leading-normal tracking-wide">Files</p>
          </a>
          <a className="flex flex-1 flex-col items-center justify-end gap-1 text-slate-500 dark:text-slate-400" href="/dashboard">
            <span className="material-symbols-outlined">psychology</span>
            <p className="text-[10px] font-medium leading-normal tracking-wide">Models</p>
          </a>
          <a className="flex flex-1 flex-col items-center justify-end gap-1 text-slate-500 dark:text-slate-400" href="/settings">
            <span className="material-symbols-outlined">settings</span>
            <p className="text-[10px] font-medium leading-normal tracking-wide">Settings</p>
          </a>
        </div>
      </nav>
    </div>
  );
}

export default UploadDocumentsPage;
