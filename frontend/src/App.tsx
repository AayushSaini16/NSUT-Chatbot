import { useState, useEffect, useRef } from "react";
import Markdown from "react-markdown";
import { ask, health, type Reply } from "./api";

const examples = [
  ["Admissions", "Which portal handled regular B.Arch admissions for 2026?"],
  ["Hostel life", "What facilities are available in NSUT hostels?"],
  ["Getting here", "Which metro station is near NSUT’s Dwarka campus?"],
  ["Academics", "When was the main campus CSE department established?"],
];
function Arrow({ up = false }: { up?: boolean }) {
  return (
    <svg
      aria-hidden="true"
      width="21"
      height="21"
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="1.8"
      strokeLinecap="round"
      strokeLinejoin="round"
    >
      <path d={up ? "M12 20V4m-7 7 7-7 7 7" : "M5 19 19 5M6 5h13v13"} />
    </svg>
  );
}
function label(url: string) {
  const name =
    new URL(url).pathname.split("/").filter(Boolean).pop() || "NSUT homepage";
  try {
    return decodeURIComponent(name).replace(/[-_]+/g, " ");
  } catch {
    return name;
  }
}

export default function App() {
  const [online, setOnline] = useState<boolean | null>(null);
  const [text, setText] = useState("");
  const [question, setQuestion] = useState("");
  const [reply, setReply] = useState<Reply | null>(null);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const input = useRef<HTMLTextAreaElement>(null);
  const active = useRef(false);
  useEffect(() => {
    let stopped = false;
    const ping = async () => {
      const ok = await health();
      if (!stopped) setOnline(ok);
    };
    void ping();
    const timer = setInterval(ping, 15000);
    return () => {
      stopped = true;
      clearInterval(timer);
    };
  }, []);
  async function send(value: string) {
    const q = value.trim();
    if (!q || active.current || q.length > 1000) return;
    active.current = true;
    setBusy(true);
    setQuestion(q);
    setReply(null);
    setError("");
    setText("");
    try {
      setReply(await ask(q));
      setOnline(true);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Request failed.");
      setText(q);
      setOnline(await health());
    } finally {
      active.current = false;
      setBusy(false);
    }
  }
  function reset() {
    setQuestion("");
    setReply(null);
    setText("");
    setError("");
    input.current?.focus();
  }
  return (
    <>
      <header>
        <div className="brand">
          <svg width="36" height="36" viewBox="0 0 40 40" aria-hidden="true">
            <rect width="40" height="40" rx="12" fill="#84263a" />
            <path
              d="M8 16 20 9l12 7M10 29h20M13 19v7m7-7v7m7-7v7"
              stroke="#fff"
              fill="none"
              strokeWidth="2.5"
              strokeLinecap="round"
            />
          </svg>
          Ask NSUT
        </div>
        <span className={"status " + (online ? "live" : "")}>
          <i />
          {online === null ? "Checking…" : online ? "Online" : "Connecting…"}
        </span>
      </header>
      <main className={question ? "compact" : ""}>
        {!question && (
          <section className="intro">
            <img src="/campus.svg" alt="" width="480" height="148" />
            <h1>
              What would you like
              <br />
              to know <em>about NSUT?</em>
            </h1>
            <p>Ask about courses, admissions or life on campus.</p>
          </section>
        )}
        {question && (
          <section className="result">
            <div className="row">
              <span>Your question</span>
              <button onClick={reset} disabled={busy}>
                New question +
              </button>
            </div>
            <h2>{question}</h2>
            <div aria-live="polite">
              {busy && (
                <p className="loading">Looking through NSUT documents…</p>
              )}
              {error && (
                <p role="alert">
                  {error} Edit the question below or send again.
                </p>
              )}
              {reply && (
                <>
                  <article>
                    <Markdown
                      skipHtml
                      allowedElements={[
                        "p",
                        "strong",
                        "em",
                        "ul",
                        "ol",
                        "li",
                        "br",
                        "code",
                        "h2",
                        "h3",
                        "blockquote",
                      ]}
                      unwrapDisallowed
                    >
                      {reply.answer}
                    </Markdown>
                  </article>
                  {reply.sources.length > 0 && (
                    <div className="sources">
                      <span>Retrieved pages</span>
                      {reply.sources.map((url) => (
                        <a
                          key={url}
                          href={url}
                          target="_blank"
                          rel="noreferrer"
                          title={url}
                        >
                          <b>{label(url)}</b>
                          <small>{new URL(url).hostname}</small>
                          <Arrow />
                        </a>
                      ))}
                    </div>
                  )}
                </>
              )}
            </div>
          </section>
        )}
        <form
          onSubmit={(e) => {
            e.preventDefault();
            void send(text);
          }}
        >
          <textarea
            ref={input}
            aria-label="Question about NSUT"
            rows={2}
            value={text}
            disabled={busy}
            maxLength={1000}
            placeholder={
              question
                ? "Ask a new, complete question…"
                : "Type your question here…"
            }
            onChange={(e) => setText(e.target.value)}
            onKeyDown={(e) => {
              if (
                e.key === "Enter" &&
                !e.shiftKey &&
                !e.nativeEvent.isComposing
              ) {
                e.preventDefault();
                void send(text);
              }
            }}
          />
          <div className="bar">
            <small>
              {text.length > 800
                ? text.length + " / 1000"
                : "Each question is independent"}
            </small>
            <button className="go" disabled={busy || !text.trim()}>
              Ask <Arrow up />
            </button>
          </div>
        </form>
        {!question && (
          <section className="suggest">
            <span>Try a question</span>
            <div className="grid">
              {examples.map(([topic, q]) => (
                <button key={topic} onClick={() => void send(q)}>
                  <strong>{topic}</strong>
                  <Arrow />
                  {q}
                </button>
              ))}
            </div>
          </section>
        )}
        <footer>
          Student-built assistant · Verify important details with{" "}
          <a href="https://nsut.ac.in" target="_blank" rel="noreferrer">
            NSUT
          </a>
          .
        </footer>
      </main>
    </>
  );
}
