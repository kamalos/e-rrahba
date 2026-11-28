import type { FormValues } from '../types/prediction'

export const REGIONS = [
  'Tanger-Tétouan-Al Hoceïma',
  "L'Oriental",
  'Fès-Meknès',
  'Rabat-Salé-Kénitra',
  'Béni Mellal-Khénifra',
  'Casablanca-Settat',
  'Marrakech-Safi',
  'Drâa-Tafilalet',
  'Souss-Massa',
  'Guelmim-Oued Noun',
  'Laâyoune-Sakia El Hamra',
  'Dakhla-Oued Ed-Dahab',
] as const

export const DEFAULT_FORM: FormValues = {
  weight: '40',
  age: '12',
  breed: 'Sardi',
  gender: 'Mâle',
  region: 'Casablanca-Settat',
  days: '7',
  demand: 60,
  rainfall: 250,
  supply: 50,
  power: 50,
}

/**
 * Pin positions on src/assets/map.png, in pixels of that image (796×846).
 * The map shows exactly the 12 regions of Morocco's regional division (same order as REGIONS).
 */
export const MAP_BOX = { x: 0, y: 0, w: 796, h: 846 }
export const REGION_PINS: Record<string, { x: number; y: number }> = {
  'Tanger-Tétouan-Al Hoceïma': { x: 576, y: 50 },
  "L'Oriental": { x: 706, y: 92 },
  'Fès-Meknès': { x: 602, y: 129 },
  'Rabat-Salé-Kénitra': { x: 530, y: 122 },
  'Béni Mellal-Khénifra': { x: 532, y: 196 },
  'Casablanca-Settat': { x: 470, y: 167 },
  'Marrakech-Safi': { x: 418, y: 251 },
  'Drâa-Tafilalet': { x: 598, y: 269 },
  'Souss-Massa': { x: 416, y: 345 },
  'Guelmim-Oued Noun': { x: 344, y: 434 },
  'Laâyoune-Sakia El Hamra': { x: 164, y: 589 },
  'Dakhla-Oued Ed-Dahab': { x: 87, y: 726 },
}

/** [min, max] per numeric feature, keyed by API field name. */
export type FeatureRanges = Record<string, [number, number]>

/** Used only until the backend tells us the real training ranges (GET /api/health). */
export const FALLBACK_RANGES: FeatureRanges = {
  weight_kg: [10, 150],
  age_months: [3, 60],
  days_before_eid: [0, 365],
  demand_index: [0, 1],
  rainfall_index: [0, 1],
  livestock_supply: [0, 500],
  purchasing_power: [0, 100],
}

/** Decimals worth showing for a slider covering [min, max]. */
export function digitsFor([min, max]: [number, number]): number {
  const w = max - min
  return w <= 2 ? 3 : w <= 20 ? 2 : w <= 200 ? 1 : 0
}
