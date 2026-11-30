async function request(url, body) {
  const response = await fetch(url, body && {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  if (!response.ok) throw new Error(`Request failed (${response.status})`);
  return response;
}

export async function fetchCharacters() {
  return (await request("/api/characters/")).json();
}

export async function fetchProjects() {
  return (await request("/assets/data/projects.json")).json();
}

export async function fetchModelInfo() {
  return (await request("/api/model/")).json();
}

export async function askQuestion(character, question, history) {
  return (await request("/api/chat/", { character, question, history })).json();
}

export async function requestSpeech(character, text) {
  const response = await request("/api/speech/", { character, text });
  return response.headers.get("content-type")?.startsWith("audio/") ? response.blob() : null;
}
