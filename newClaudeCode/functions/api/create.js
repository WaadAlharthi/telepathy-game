import { PROMPTS, GROUP_TTL_SECONDS, json } from "../../src/game.js";

export async function onRequestPost({ env }) {
  const now = Math.floor(Date.now() / 1000);
  const prompt = PROMPTS[Math.floor(Math.random() * PROMPTS.length)];

  // Drop expired groups and their answers
  await env.DB.batch([
    env.DB.prepare("DELETE FROM groups WHERE created_at < ?").bind(now - GROUP_TTL_SECONDS),
    env.DB.prepare("DELETE FROM answers WHERE code NOT IN (SELECT code FROM groups)"),
  ]);

  // 4-digit code, 1000-9999. INSERT OR IGNORE makes the uniqueness check atomic.
  for (let i = 0; i < 50; i++) {
    const code = 1000 + Math.floor(Math.random() * 9000);
    const res = await env.DB
      .prepare("INSERT OR IGNORE INTO groups (code, prompt, created_at) VALUES (?, ?, ?)")
      .bind(code, prompt, now)
      .run();
    if (res.meta.changes === 1) {
      return json({ groupCode: code, prompt });
    }
  }
  return json({ error: "Could not allocate a group code" }, 503);
}
