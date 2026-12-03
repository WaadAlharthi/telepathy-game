import {
  MSG_NOT_FOUND, MSG_WAITING,
  json, readJson, parseCode, getGroup,
} from "../../src/game.js";

export async function onRequestPost({ request, env }) {
  const { groupCode } = await readJson(request);
  const group = await getGroup(env, parseCode(groupCode));

  if (!group) {
    return json({ groupCode, prompt: null, result: MSG_NOT_FOUND });
  }
  const result = group.result === null ? MSG_WAITING : `${group.result}%`;
  return json({ groupCode, prompt: group.prompt, result });
}
