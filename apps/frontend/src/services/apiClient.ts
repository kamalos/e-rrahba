/**
 * Centralized HTTP client. Every request to the backend goes through `request()`,
 * so base URL and error handling live in one place.
 * The base URL comes from VITE_API_BASE_URL (see .env.example); no secrets here.
 */
const BASE_URL = (import.meta.env.VITE_API_BASE_URL ?? 'http://localhost:8000').replace(/\/$/, '')

export class ApiError extends Error {
  constructor(
    public status: number, // 0 = network error (backend unreachable)
    public code: string,
    message: string,
  ) {
    super(message)
    this.name = 'ApiError'
  }
}

/** Turns FastAPI error bodies into a readable French message. */
function parseError(status: number, body: unknown): ApiError {
  const detail = (body as { detail?: unknown } | null)?.detail
  if (detail && !Array.isArray(detail) && typeof detail === 'object') {
    const d = detail as { code?: string; message?: string }
    if (d.code === 'model_unavailable') {
      return new ApiError(status, d.code, "Le modèle de prédiction n'est pas encore disponible sur le serveur.")
    }
    return new ApiError(status, d.code ?? 'error', d.message ?? `Erreur serveur (${status}).`)
  }
  if (status === 422 && Array.isArray(detail)) {
    const first = detail[0] as { loc?: string[]; msg?: string } | undefined
    const field = first?.loc?.slice(-1)[0]
    return new ApiError(status, 'validation_error', `Valeur invalide${field ? ` pour « ${field} »` : ''} : ${first?.msg ?? 'vérifiez le formulaire.'}`)
  }
  return new ApiError(status, 'error', `Erreur serveur (${status}).`)
}

export async function request<T>(path: string, init?: RequestInit): Promise<T> {
  let res: Response
  try {
    res = await fetch(`${BASE_URL}${path}`, {
      ...init,
      headers: { 'Content-Type': 'application/json', ...init?.headers },
    })
  } catch {
    throw new ApiError(0, 'network_error', 'Impossible de joindre le serveur. Vérifiez que le backend est lancé.')
  }
  const body = await res.json().catch(() => null)
  if (!res.ok) throw parseError(res.status, body)
  return body as T
}
