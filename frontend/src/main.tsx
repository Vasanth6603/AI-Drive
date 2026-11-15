import React from "react";
import { createRoot } from "react-dom/client";
import "./style.css";

function App() {
  return (
    <main className="shell">
      <header>
        <span className="mark">AD</span>
        <div>
          <h1>AI Drive</h1>
          <p>Your files, ready to answer.</p>
        </div>
      </header>
      <section className="welcome">
        <p className="eyebrow">PRIVATE DOCUMENT WORKSPACE</p>
        <h2>What would you like to find?</h2>
        <p>Ask a question about your documents or describe the file you remember.</p>
        <div className="search">
          <input aria-label="Ask about your files" placeholder="Ask about your files…" />
          <button type="button" aria-label="Send question">→</button>
        </div>
        <p className="hint">Your search is limited to your own files.</p>
      </section>
    </main>
  );
}

createRoot(document.getElementById("root")!).render(
  <React.StrictMode>
    <App />
  </React.StrictMode>,
);
