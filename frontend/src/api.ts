const base = (import.meta.env.VITE_API_URL || "http://127.0.0.1:8000").replace(
  /\/+$/,
  "",
);
export type Reply = { answer: string; sources: string[] };

export async function health() {
  try {
    const r = await fetch(base + "/health", {
      signal: AbortSignal.timeout(5000),
      cache: "no-store",
    });
    return r.ok && (await r.json()).status === "ready";
  } catch {
    return false;
  }
}

function validSource(value: unknown): value is string {
  if (typeof value !== "string") return false;
  try {
    const u = new URL(value);
    return (
      ["http:", "https:"].includes(u.protocol) &&
      !u.username &&
      !u.password &&
      (u.hostname === "nsut.ac.in" || u.hostname.endsWith(".nsut.ac.in"))
    );
  } catch {
    return false;
  }
}

export async function ask(question: string): Promise<Reply> {
  let res: Response;
  try {
    res = await fetch(base + "/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ question }),
      signal: AbortSignal.timeout(120000),
    });
  } catch {
    throw new Error(
      "The assistant did not respond. Check the backend and try again.",
    );
  }
  const data = await res.json().catch(() => null);
  if (!res.ok)
    throw new Error(
      typeof data?.detail === "string"
        ? data.detail
        : "The request failed. Please try again.",
    );
  if (
    typeof data?.answer !== "string" ||
    !data.answer.trim() ||
    !Array.isArray(data.sources)
  )
    throw new Error("Incomplete server response. Please retry.");
  return {
    answer: data.answer,
    sources: [...new Set<string>(data.sources.filter(validSource))],
  };
}
