export function apiUrl() {
  const url = process.env.API_URL;
  if (!url) throw new Error('API_URL is not set: create .env.local');
  return url.replace(/\/$/, '');
}
export async function getJson<T>(path: string): Promise<T> {
  const res = await fetch(`${apiUrl()}${path}`, { cache: 'no-store' });
  if (!res.ok) throw new Error(`API error: ${res.status}`);
  return res.json();
}
