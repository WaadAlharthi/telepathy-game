import { MSG_NOT_FOUND, json, readJson, parseCode, getGroup } from "../../src/game.js";

export async function onRequestPost({ request, env }) {
  const { groupCode } = await readJson(request);
  const group = await getGroup(env, parseCode(groupCode));
  const prompt = group ? group.prompt : MSG_NOT_FOUND;
  return json({ groupCode, prompt });
}
