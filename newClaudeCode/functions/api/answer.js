import {
  MSG_NOT_FOUND, MSG_WAITING, MAX_ANSWERS,
  json, readJson, parseCode, getGroup, telepathyScore,
} from "../../src/game.js";

export async function onRequestPost({ request, env }) {
  const body = await readJson(request);
  const groupCode = body.groupCode;
  const answer = String(body.answer ?? "").trim().slice(0, 200);
  const code = parseCode(groupCode);

  const group = await getGroup(env, code);
  if (!group) {
    return json({ groupCode, prompt: null, result: MSG_NOT_FOUND });
  }
  if (!answer) {
    return json({ groupCode, prompt: group.prompt, result: MSG_WAITING });
  }

  // Duplicate answers are allowed (the original padded them with spaces to
  // force them into a Redis set; a table doesn't need that).
  await env.DB
    .prepare("INSERT INTO answers (code, answer, created_at) VALUES (?, ?, ?)")
    .bind(code, answer, Math.floor(Date.now() / 1000))
    .run();

  const { results } = await env.DB
    .prepare("SELECT answer FROM answers WHERE code = ? ORDER BY id DESC LIMIT ?")
    .bind(code, MAX_ANSWERS)
    .all();
  const answers = results.map((r) => r.answer).reverse();

  let result;
  if (answers.length > 1) {
    const score = await telepathyScore(env, answers);
    const pct = Math.round(100 * score * 100) / 100;
    await env.DB.prepare("UPDATE groups SET result = ? WHERE code = ?").bind(pct, code).run();
    result = `${pct}%`;
  } else {
    result = MSG_WAITING;
  }

  return json({ groupCode, prompt: group.prompt, result });
}
