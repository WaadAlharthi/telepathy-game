// Shared logic for the Telepathy Game API (ported from rest-server.py)

export const PROMPTS = [
  "The best weather is ..",
  "Think of a color",
  "The biggest news right now is ..",
  "Think of a Music genre",
  "Think of an animal",
];

// Workers AI embedding model (the original used paraphrase-MiniLM-L6-v2,
// which isn't available on Workers AI).
export const EMBEDDING_MODEL = "@cf/baai/bge-base-en-v1.5";

// BGE models give higher cosine scores for unrelated text than MiniLM did.
// If scores feel inflated, set this to ~0.4-0.6 to rescale: (cos - floor) / (1 - floor).
export const COSINE_FLOOR = 0;

export const MAX_ANSWERS = 100;               // Workers AI batch limit
export const GROUP_TTL_SECONDS = 24 * 60 * 60; // groups expire after 24h

// These strings are compared literally by index.html - don't change them.
export const MSG_NOT_FOUND = "This group code doesn't exist!";
export const MSG_WAITING = "Waiting for your freinds' answers";

export function json(data, status = 200) {
  return new Response(JSON.stringify(data), {
    status,
    headers: { "content-type": "application/json" },
  });
}

export async function readJson(request) {
  try {
    return await request.json();
  } catch {
    return {};
  }
}

// Returns an integer group code or null if the value isn't one.
export function parseCode(value) {
  const n = Number(value);
  return Number.isInteger(n) ? n : null;
}

export async function getGroup(env, code) {
  if (code === null) return null;
  return env.DB.prepare("SELECT code, prompt, result FROM groups WHERE code = ?")
    .bind(code)
    .first();
}

function cosine(a, b) {
  let dot = 0, na = 0, nb = 0;
  for (let i = 0; i < a.length; i++) {
    dot += a[i] * b[i];
    na += a[i] * a[i];
    nb += b[i] * b[i];
  }
  return dot / Math.max(Math.sqrt(na) * Math.sqrt(nb), 1e-6);
}

const adjust = (c) =>
  COSINE_FLOOR > 0 ? Math.max(0, (c - COSINE_FLOOR) / (1 - COSINE_FLOOR)) : c;

// Same scoring as the original telepathygame()/similarity():
// sum of cosine similarity over all pairs, divided by the number of answers,
// then the original boosts.
export async function telepathyScore(env, sentences) {
  const n = sentences.length;
  const { data } = await env.AI.run(EMBEDDING_MODEL, { text: sentences });

  let total = 0;
  for (let i = 0; i < n; i++) {
    for (let j = i + 1; j < n; j++) {
      total += adjust(cosine(data[i], data[j]));
    }
  }

  let result = total / n;
  if (n === 2) {
    result = Math.min(1, result * 2);
  } else {
    result = Math.max(result, result * 1.3);
    result = Math.min(1, result * 1.3);
  }
  return result;
}
