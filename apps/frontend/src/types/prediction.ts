export const BREEDS = ['Sardi', 'Timahdite', 'Beni Guil', "D'man", 'Boujaad', 'Autre'] as const
export type Breed = (typeof BREEDS)[number]

export const GENDERS = ['Mâle', 'Femelle'] as const
export type Gender = (typeof GENDERS)[number]

/** Values sent to the (future) FastAPI /predict endpoint. */
export interface PredictionInput {
  weightKg: number
  ageMonths: number
  breed: Breed
  gender: Gender
  region: string
  daysBeforeEid: number
  demandIndex: number // 0–100
  rainfallIndex: number
  livestockSupply: number // 0–100
  purchasingPower: number // 0–100
}

export interface PredictionRecord extends PredictionInput {
  id: string
  createdAt: string // ISO date
  predictedPrice: number // DH
}

/** Raw form state: numeric text fields stay strings until validated. */
export interface FormValues {
  weight: string
  age: string
  breed: Breed
  gender: Gender
  region: string
  days: string
  demand: number
  rainfall: number
  supply: number
  power: number
}

export type FormErrors = Partial<Record<'weight' | 'age' | 'days' | 'region', string>>
