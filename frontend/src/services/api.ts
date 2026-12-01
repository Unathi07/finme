async function request(path: string, method: string, body?: unknown) {
  const base = import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000/api/v1";
  const response = await fetch(base + path, {
    method,
    headers: body === undefined ? undefined : { "Content-Type": "application/json" },
    body: body === undefined ? undefined : JSON.stringify(body),
  });
  if (!response.ok) throw new Error(`Request failed (${response.status})`);
  return response;
}
export async function apiGet<T>(path: string): Promise<T> {
  return (await request(path, "GET")).json();
}
export async function apiPost<T>(path: string, body: unknown): Promise<T> {
  return (await request(path, "POST", body)).json();
}
export async function apiPatch<T>(path: string, body: unknown): Promise<T> {
  return (await request(path, "PATCH", body)).json();
}
export async function apiDelete(path: string): Promise<void> {
  await request(path, "DELETE");
}
