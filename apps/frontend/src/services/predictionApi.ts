import type { PredictionInput, PredictionRecord } from '../types/prediction'
import { request } from './apiClient'

/** Shape returned by the FastAPI backend (snake_case). */
interface ApiPrediction {
  id: number
  weight_kg: number
  age_months: number
  breed: PredictionRecord['breed']
  gender: PredictionRecord['gender']
  region: string
  days_before_eid: number
  demand_index: number
  rainfall_index: number
  livestock_supply: number
  purchasing_power: number
  predicted_price: number
  created_at: string
}

interface ApiPage { items: ApiPrediction[]; total: number; limit: number; offset: number }

const fromApi = (p: ApiPrediction): PredictionRecord => ({
  id: String(p.id),
  createdAt: p.created_at,
  weightKg: p.weight_kg,
  ageMonths: p.age_months,
  breed: p.breed,
  gender: p.gender,
  region: p.region,
  daysBeforeEid: p.days_before_eid,
  demandIndex: p.demand_index,
  rainfallIndex: p.rainfall_index,
  livestockSupply: p.livestock_supply,
  purchasingPower: p.purchasing_power,
  predictedPrice: p.predicted_price,
})

const toApi = (i: PredictionInput) => ({
  weight_kg: i.weightKg,
  age_months: i.ageMonths,
  breed: i.breed,
  gender: i.gender,
  region: i.region,
  days_before_eid: i.daysBeforeEid,
  demand_index: i.demandIndex,
  rainfall_index: i.rainfallIndex,
  livestock_supply: i.livestockSupply,
  purchasing_power: i.purchasingPower,
})

/** POST /api/predictions — the backend computes AND saves the prediction. */
export async function createPrediction(input: PredictionInput): Promise<PredictionRecord> {
  return fromApi(await request<ApiPrediction>('/api/predictions', { method: 'POST', body: JSON.stringify(toApi(input)) }))
}

/** GET /api/predictions — newest first. */
export async function listPredictions(limit = 100, offset = 0): Promise<{ items: PredictionRecord[]; total: number }> {
  const page = await request<ApiPage>(`/api/predictions?limit=${limit}&offset=${offset}`)
  return { items: page.items.map(fromApi), total: page.total }
}

export interface ModelInfo {
  modelLoaded: boolean
  /** Categories the trained model knows (breed, gender, region); undefined if no model is loaded. */
  supportedValues?: Record<string, string[]>
  /** Min/max of each numeric feature in the training data. */
  trainRanges?: Record<string, [number, number]>
}

/** GET /api/health — used to only offer categories the model was trained on. */
export async function getModelInfo(): Promise<ModelInfo> {
  const h = await request<{
    model_loaded: boolean
    supported_values?: Record<string, string[]> | null
    train_ranges?: Record<string, number[]> | null
  }>('/api/health')
  const trainRanges = h.train_ranges
    ? Object.fromEntries(Object.entries(h.train_ranges).map(([k, v]) => [k, [v[0], v[1]] as [number, number]]))
    : undefined
  return { modelLoaded: h.model_loaded, supportedValues: h.supported_values ?? undefined, trainRanges }
}
