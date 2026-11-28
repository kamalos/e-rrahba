import { BREEDS, GENDERS } from '../types/prediction'
import { FALLBACK_RANGES, type FeatureRanges } from '../data/formOptions'
import type { FormErrors, FormValues, PredictionInput } from '../types/prediction'

const num = (v: string) => (v.trim() === '' ? NaN : Number(v))

const fmt = (n: number) => String(Number(n.toFixed(2)))

export function validateForm(v: FormValues, ranges: FeatureRanges = FALLBACK_RANGES): { errors: FormErrors; input?: PredictionInput } {
  const errors: FormErrors = {}
  const weight = num(v.weight)
  const age = num(v.age)
  const days = num(v.days)
  const [wLo, wHi] = ranges.weight_kg ?? FALLBACK_RANGES.weight_kg
  const [aLo, aHi] = ranges.age_months ?? FALLBACK_RANGES.age_months
  const [dLo, dHi] = ranges.days_before_eid ?? FALLBACK_RANGES.days_before_eid

  if (Number.isNaN(weight)) errors.weight = 'Indiquez le poids.'
  else if (weight < wLo || weight > wHi) errors.weight = `Le poids doit être entre ${fmt(wLo)} et ${fmt(wHi)} kg (plage du jeu de données).`

  if (Number.isNaN(age)) errors.age = "Indiquez l'âge.";
  else if (age < aLo || age > aHi) errors.age = `L'âge doit être entre ${fmt(aLo)} et ${fmt(aHi)} mois (plage du jeu de données).`

  if (Number.isNaN(days)) errors.days = 'Indiquez le nombre de jours.'
  else if (!Number.isInteger(days) || days < dLo || days > dHi) errors.days = `Entrez un nombre entier entre ${fmt(dLo)} et ${fmt(dHi)}.`

  if (!v.region) errors.region = 'Choisissez une région.'
  if (!BREEDS.includes(v.breed) || !GENDERS.includes(v.gender)) return { errors }

  if (Object.keys(errors).length) return { errors }
  return {
    errors,
    input: {
      weightKg: weight,
      ageMonths: age,
      breed: v.breed,
      gender: v.gender,
      region: v.region,
      daysBeforeEid: days,
      demandIndex: v.demand,
      rainfallIndex: v.rainfall,
      livestockSupply: v.supply,
      purchasingPower: v.power,
    },
  }
}
