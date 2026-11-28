import { useCallback, useEffect, useState } from 'react'
import { MapPin } from 'lucide-react'
import PredictionForm from '../components/PredictionForm'
import PredictionHistory from '../components/PredictionHistory'
import PredictionResult from '../components/PredictionResult'
import RegionMap from '../components/RegionMap'
import sheepImg from '../assets/sheep.png'
import { DEFAULT_FORM, digitsFor, FALLBACK_RANGES, REGIONS, type FeatureRanges } from '../data/formOptions'
import { ApiError } from '../services/apiClient'
import { createPrediction, getModelInfo, listPredictions } from '../services/predictionApi'
import { BREEDS } from '../types/prediction'
import type { Breed, FormErrors, FormValues, PredictionRecord } from '../types/prediction'
import { validateForm } from '../utils/validation'

export default function Prediction() {
  const [values, setValues] = useState<FormValues>(DEFAULT_FORM)
  const [errors, setErrors] = useState<FormErrors>({})
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState<PredictionRecord | null>(null)
  const [history, setHistory] = useState<PredictionRecord[]>([])
  const [historyTotal, setHistoryTotal] = useState(0)
  const [historyLoading, setHistoryLoading] = useState(true)
  const [historyError, setHistoryError] = useState<string | null>(null)
  const [submitError, setSubmitError] = useState<string | null>(null)

  // Only offer the breeds/regions the trained model has seen (from GET /api/health).
  const [supported, setSupported] = useState<Record<string, string[]> | null>(null)
  const [trainRanges, setTrainRanges] = useState<FeatureRanges | null>(null)
  useEffect(() => {
    getModelInfo()
      .then((i) => { setSupported(i.supportedValues ?? null); setTrainRanges(i.trainRanges ?? null) })
      .catch(() => undefined)
  }, [])
  const ranges: FeatureRanges = { ...FALLBACK_RANGES, ...(trainRanges ?? {}) }

  // Once we know the dataset's real ranges, put the controls inside them (sliders at the midpoint).
  useEffect(() => {
    if (!trainRanges) return
    const clamp = (x: number, [lo, hi]: [number, number]) => Math.min(Math.max(x, lo), hi)
    const mid = (key: string) => {
      const rg = ranges[key]
      return Number(((rg[0] + rg[1]) / 2).toFixed(digitsFor(rg)))
    }
    setValues((v) => ({
      ...v,
      weight: String(clamp(Number(v.weight), ranges.weight_kg)),
      age: String(clamp(Number(v.age), ranges.age_months)),
      days: String(Math.round(clamp(Number(v.days), ranges.days_before_eid))),
      demand: mid('demand_index'),
      rainfall: mid('rainfall_index'),
      supply: mid('livestock_supply'),
      power: mid('purchasing_power'),
    }))
  }, [trainRanges]) // eslint-disable-line react-hooks/exhaustive-deps
  const breeds = (supported?.breed ?? BREEDS) as readonly Breed[]
  const regions = (supported?.region ?? REGIONS) as readonly string[]
  useEffect(() => {
    setValues((v) => ({
      ...v,
      breed: breeds.includes(v.breed) ? v.breed : breeds[0],
      region: regions.includes(v.region) ? v.region : regions[0],
    }))
  }, [supported]) // eslint-disable-line react-hooks/exhaustive-deps

  // History lives in the backend database; reload it on mount and after each prediction.
  const loadHistory = useCallback(async () => {
    try {
      const { items, total } = await listPredictions()
      setHistory(items)
      setHistoryTotal(total)
      setHistoryError(null)
    } catch (e) {
      setHistoryError(e instanceof ApiError ? e.message : "Impossible de charger l'historique.")
    } finally {
      setHistoryLoading(false)
    }
  }, [])

  useEffect(() => { void loadHistory() }, [loadHistory])

  const patch = (p: Partial<FormValues>) => {
    setValues((v) => ({ ...v, ...p }))
    setErrors((e) => {
      const next = { ...e }
      for (const k of Object.keys(p)) delete next[k as keyof FormErrors]
      return next
    })
  }

  const submit = async () => {
    const { errors: errs, input } = validateForm(values, ranges)
    setErrors(errs)
    if (!input) return
    setLoading(true)
    setSubmitError(null)
    try {
      setResult(await createPrediction(input)) // real backend prediction, already saved
      await loadHistory()
    } catch (e) {
      setSubmitError(e instanceof ApiError ? e.message : 'Une erreur inattendue est survenue.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <>
      <section className="mx-auto grid max-w-[1600px] gap-6 px-4 py-6 sm:px-8 lg:py-3 lg:h-[calc(100dvh-4.5rem)] lg:min-h-[660px] lg:grid-cols-[minmax(0,1.05fr)_minmax(0,1fr)] lg:items-center lg:gap-8">
        <div className="min-w-0">
          <PredictionForm ranges={ranges} breeds={breeds} regions={regions} values={values} errors={errors} loading={loading} message={submitError ? { type: 'error', text: submitError } : historyError ? { type: 'error', text: historyError } : historyLoading ? { type: 'info', text: "Chargement de l'historique…" } : history.length === 0 ? { type: 'info', text: 'Historique : aucune estimation pour le moment.' } : null} onChange={patch} onSubmit={submit} />
        </div>

        <div className="relative min-w-0 lg:h-full lg:max-h-[calc(100dvh-8rem)]">
          <div className="pointer-events-none absolute inset-0 hidden rounded-[3rem] bg-sand/60 lg:block [mask-image:radial-gradient(ellipse_at_center,black_55%,transparent_100%)]" aria-hidden />

          <div className="relative hidden h-full lg:block">
            <p className="absolute right-0 top-2 z-10 hidden max-w-[11rem] items-center gap-2 rounded-2xl border border-line bg-white/80 px-3 py-2 text-xs text-muted shadow-sm xl:flex">
              <MapPin size={16} className="shrink-0 text-forest" aria-hidden />
              Choisissez votre région sur la carte
            </p>
            <div className="absolute inset-y-0 left-0 flex w-[78%] items-center">
              <RegionMap regions={regions} selected={values.region} onSelect={(region) => patch({ region })} />
            </div>
            <img src={sheepImg} alt="Bélier" className="pointer-events-none absolute bottom-0 right-0 w-[40%] max-w-[300px] select-none mix-blend-multiply [mask-image:linear-gradient(to_right,transparent,black_18%)]" />
          </div>

          {result && (
            <div className="mt-2 lg:absolute lg:bottom-2 lg:left-2 lg:z-20 lg:mt-0 lg:w-[min(24rem,70%)]">
              <PredictionResult record={result} onClose={() => setResult(null)} />
            </div>
          )}
        </div>
      </section>

      {history.length > 0 && <PredictionHistory records={history} total={historyTotal} />}
    </>
  )
}
