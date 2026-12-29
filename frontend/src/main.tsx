import { ChangeEvent, useCallback, useEffect, useState } from "react";
import { createRoot } from "react-dom/client";
import "./style.css";

const API = "http://localhost:8000";
type DriveFile = { id: string; name: string; content_type: string | null; size_bytes: number; created_at: string };

function sizeLabel(bytes: number) {
  return bytes < 1024 * 1024 ? `${Math.max(1, Math.round(bytes / 1024))} KB` : `${(bytes / 1024 / 1024).toFixed(1)} MB`;
}

function App() {
  const [files, setFiles] = useState<DriveFile[]>([]);
  const [query, setQuery] = useState("");
  const [message, setMessage] = useState("");
  const [loading, setLoading] = useState(true);
  const [busy, setBusy] = useState(false);

  const refresh = useCallback(async (search = "") => {
    try {
      const url = search.trim() ? `${API}/api/search?q=${encodeURIComponent(search)}` : `${API}/api/files`;
      const response = await fetch(url);
      if (!response.ok) throw new Error("Could not reach the API. Is the backend running?");
      setFiles(await response.json());
      setMessage("");
    } catch (error) {
      setMessage(error instanceof Error ? error.message : "Could not load files.");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => { void refresh(); }, [refresh]);

  async function onSearch(event: React.FormEvent) {
    event.preventDefault();
    setLoading(true);
    await refresh(query);
  }

  async function onUpload(event: ChangeEvent<HTMLInputElement>) {
    const chosen = event.target.files?.[0];
    if (!chosen) return;
    setBusy(true);
    setMessage("");
    const form = new FormData();
    form.append("file", chosen);
    try {
      const response = await fetch(`${API}/api/files`, { method: "POST", body: form });
      const result = await response.json();
      if (!response.ok) throw new Error(result.detail || "Upload failed.");
      setQuery("");
      await refresh();
      setMessage(`${chosen.name} added to your drive.`);
    } catch (error) {
      setMessage(error instanceof Error ? error.message : "Upload failed.");
    } finally {
      setBusy(false);
      event.target.value = "";
    }
  }

  async function onDelete(file: DriveFile) {
    if (!window.confirm(`Delete “${file.name}”?`)) return;
    const response = await fetch(`${API}/api/files/${file.id}`, { method: "DELETE" });
    if (!response.ok) { setMessage("Could not delete that file."); return; }
    await refresh(query);
    setMessage("File deleted.");
  }

  return <main className="shell">
    <header className="topbar">
      <div className="brand"><span className="mark">AD</span><div><h1>AI Drive</h1><p>Your private document workspace</p></div></div>
      <label className={`upload-button ${busy ? "disabled" : ""}`}>
        {busy ? "Uploading…" : "+ Add files"}
        <input type="file" accept=".docx,.txt,.pdf,.xlsx,.csv" onChange={onUpload} disabled={busy} />
      </label>
    </header>
    <section className="hero">
      <p className="eyebrow">YOUR DOCUMENTS, IN ONE PLACE</p>
      <h2>Find what you need.</h2>
      <p className="intro">Search file names and readable text inside your documents.</p>
      <form className="search" onSubmit={onSearch}>
        <span className="search-icon">⌕</span>
        <input aria-label="Search files" placeholder="Search your files…" value={query} onChange={e => setQuery(e.target.value)} />
        {query && <button className="clear" type="button" onClick={() => { setQuery(""); void refresh(); }}>Clear</button>}
        <button className="search-button" type="submit">Search</button>
      </form>
      <p className="hint">PDF, DOCX, TXT, XLSX and CSV · Up to 10 MB per file</p>
    </section>
    <section className="library">
      <div className="section-heading"><div><h3>{query ? "Search results" : "Your files"}</h3><p>{loading ? "Loading…" : `${files.length} ${files.length === 1 ? "document" : "documents"}`}</p></div></div>
      {message && <div className="notice" role="status">{message}</div>}
      {!loading && files.length === 0 && <div className="empty"><div className="empty-icon">▤</div><h4>{query ? "No matching documents" : "Your drive is ready"}</h4><p>{query ? "Try another word or search a phrase from inside a document." : "Upload a document to get started. You can search its name and extracted text."}</p></div>}
      {files.length > 0 && <div className="file-list">{files.map(file => <article className="file-row" key={file.id}>
        <div className="file-icon">{file.name.split(".").pop()?.toUpperCase().slice(0, 4)}</div>
        <div className="file-info"><strong>{file.name}</strong><span>{sizeLabel(file.size_bytes)} · {new Date(file.created_at).toLocaleDateString()}</span></div>
        <a className="download" href={`${API}/api/files/${file.id}/download`}>Download</a>
        <button className="delete" type="button" onClick={() => void onDelete(file)} aria-label={`Delete ${file.name}`}>Delete</button>
      </article>)}</div>}
    </section>
    <footer>Local prototype · Files are stored on this computer</footer>
  </main>;
}

createRoot(document.getElementById("root")!).render(<App />);
