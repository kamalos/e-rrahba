import type { ComponentType, ReactNode } from 'react'
import { Beef, Calculator, CalendarDays, ChevronDown, Loader2, MapPin, Scale, Venus } from 'lucide-react'
import { digitsFor, FALLBACK_RANGES, type FeatureRanges } from '../data/formOptions'
import { GENDERS } from '../types/prediction'
import type { Breed, FormErrors, FormValues, Gender } from '../types/prediction'

interface Props {
  values: FormValues
  errors: FormErrors
  loading: boolean
  message: { type: 'error' | 'info'; text: string } | null
  breeds: readonly Breed[]
  regions: readonly string[]
  ranges: FeatureRanges
  onChange: (patch: Partial<FormValues>) => void
  onSubmit: () => void
}

type Icon = ComponentType<{ size?: number; className?: string; 'aria-hidden'?: boolean }>

const control =
  'w-full min-h-11 rounded-xl border bg-white px-3 text-[15px] text-ink shadow-sm transition focus:border-forest focus:outline-none focus:ring-2 focus:ring-forest/25'

function Field({ id, label, icon: Icon, error, children }: { id: string; label: string; icon?: Icon; error?: string; children: ReactNode }) {
  return (
    <div className="min-w-0">
      <label htmlFor={id} className="mb-1.5 flex items-center gap-2 text-[15px] font-medium text-muted">
        {Icon && <Icon size={18} className="text-forest" aria-hidden />}
        {label}
      </label>
      {children}
      {error && <p id={`${id}-error`} role="alert" className="mt-1 text-sm text-red-700">{error}</p>}
    </div>
  )
}

function NumberInput({ id, value, suffix, error, min, max, onChange }: { id: string; value: string; suffix: string; error?: string; min: number; max: number; onChange: (v: string) => void }) {
  return (
    <div className={`flex overflow-hidden rounded-xl border bg-white shadow-sm focus-within:border-forest focus-within:ring-2 focus-within:ring-forest/25 ${error ? 'border-red-400' : 'border-line'}`}>
      <input
        id={id}
        type="number"
        inputMode="decimal"
        min={min}
        max={max}
        value={value}
        onChange={(e) => onChange(e.target.value)}
        aria-invalid={!!error}
        aria-describedby={error ? `${id}-error` : undefined}
        className="min-h-11 min-w-0 flex-1 bg-transparent px-3 text-[15px] focus:outline-none"
      />
      <span className="grid place-items-center bg-sand px-4 text-sm text-muted">{suffix}</span>
    </div>
  )
}

function Select<T extends string>({ id, value, options, error, onChange }: { id: string; value: T; options: readonly T[]; error?: string; onChange: (v: T) => void }) {
  return (
    <div className="relative">
      <select
        id={id}
        value={value}
        onChange={(e) => onChange(e.target.value as T)}
        aria-invalid={!!error}
        className={`${control} appearance-none pr-9 ${error ? 'border-red-400' : 'border-line'}`}
      >
        {options.map((o) => <option key={o}>{o}</option>)}
      </select>
      <ChevronDown size={18} className="pointer-events-none absolute right-3 top-1/2 -translate-y-1/2 text-ink" aria-hidden />
    </div>
  )
}

function Slider({ id, label, value, range, onChange }: { id: string; label: string; value: number; range: [number, number]; onChange: (v: number) => void }) {
  const digits = digitsFor(range)
  return (
    <div className="min-w-0">
      <label htmlFor={id} className="flex items-center justify-between gap-2 text-[15px] font-medium text-muted">
        {label}
        <output htmlFor={id} className="font-semibold text-forest">{value.toFixed(digits)}</output>
      </label>
      <input id={id} type="range" min={range[0]} max={range[1]} step={10 ** -digits} value={value}
        onChange={(e) => onChange(Number(e.target.value))} className="mt-1 h-6 w-full cursor-pointer" />
    </div>
  )
}

export default function PredictionForm({ values, errors, loading, message, breeds, regions, ranges, onChange, onSubmit }: Props) {
  const r = (key: string): [number, number] => ranges[key] ?? FALLBACK_RANGES[key]
  return (
    <form
      noValidate
      onSubmit={(e) => { e.preventDefault(); onSubmit() }}
      className="rounded-3xl border border-line/70 bg-white/70 p-5 shadow-[0_8px_30px_rgba(31,77,58,0.06)] sm:p-6"
    >
      <h1 className="text-3xl font-extrabold tracking-tight text-forest sm:text-4xl lg:text-[2rem]">Quel est le prix de ce khrouf ?</h1>
      <p className="mt-2 max-w-xl text-[17px] leading-snug text-muted">
        Remplissez les informations ci-dessous pour obtenir une estimation du prix du mouton au Maroc.
      </p>

      <div className="mt-4 grid grid-cols-1 gap-x-5 gap-y-3 sm:grid-cols-2">
        <Field id="weight" label="Poids (kg)" icon={Scale} error={errors.weight}>
          <NumberInput id="weight" value={values.weight} suffix="kg" min={r('weight_kg')[0]} max={r('weight_kg')[1]} error={errors.weight} onChange={(v) => onChange({ weight: v })} />
        </Field>
        <Field id="age" label="Âge (mois)" icon={CalendarDays} error={errors.age}>
          <NumberInput id="age" value={values.age} suffix="mois" min={r('age_months')[0]} max={r('age_months')[1]} error={errors.age} onChange={(v) => onChange({ age: v })} />
        </Field>
        <Field id="breed" label="Race" icon={Beef}>
          <Select<Breed> id="breed" value={values.breed} options={breeds} onChange={(breed) => onChange({ breed })} />
        </Field>
        <Field id="gender" label="Sexe" icon={Venus}>
          <Select<Gender> id="gender" value={values.gender} options={GENDERS} onChange={(gender) => onChange({ gender })} />
        </Field>
        <Field id="region" label="Région" icon={MapPin} error={errors.region}>
          <Select id="region" value={values.region} options={regions} error={errors.region} onChange={(region) => onChange({ region })} />
        </Field>
        <Field id="days" label="Jours avant l'Aïd" icon={CalendarDays} error={errors.days}>
          <NumberInput id="days" value={values.days} suffix="jours" min={r('days_before_eid')[0]} max={r('days_before_eid')[1]} error={errors.days} onChange={(v) => onChange({ days: v })} />
        </Field>
      </div>

      <fieldset className="mt-3 grid grid-cols-1 gap-x-5 gap-y-1 rounded-2xl bg-sand/60 p-3 sm:grid-cols-2">
        <legend className="sr-only">Contexte du marché</legend>
        <Slider id="demand" label="Demande culturelle (indice)" value={values.demand} range={r('demand_index')} onChange={(demand) => onChange({ demand })} />
        <Slider id="rainfall" label="Pluviométrie (indice)" value={values.rainfall} range={r('rainfall_index')} onChange={(rainfall) => onChange({ rainfall })} />
        <Slider id="supply" label="Offre de cheptel estimée" value={values.supply} range={r('livestock_supply')} onChange={(supply) => onChange({ supply })} />
        <Slider id="power" label="Pouvoir d'achat (indice)" value={values.power} range={r('purchasing_power')} onChange={(power) => onChange({ power })} />
      </fieldset>

      <button
        type="submit"
        disabled={loading}
        className="mt-4 flex min-h-12 w-full items-center justify-center gap-3 rounded-full bg-forest text-base font-semibold text-white shadow-md transition hover:bg-forest-soft active:scale-[.99] disabled:cursor-wait disabled:opacity-80"
      >
        {loading ? <Loader2 className="animate-spin" size={20} aria-hidden /> : <Calculator size={20} aria-hidden />}
        {loading ? 'Calcul en cours…' : 'Calculer le prix'}
      </button>

      <p className="mt-2 text-center text-xs text-muted">
        E-RRAHBA peut faire des erreurs. Ne prenez pas les résultats des prix au sérieux.
      </p>

      {message && (
        <p role={message.type === 'error' ? 'alert' : 'status'} className={`mt-3 text-center text-sm ${message.type === 'error' ? 'font-medium text-red-700' : 'text-muted'}`}>
          {message.text}
        </p>
      )}
    </form>
  )
}
