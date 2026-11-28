import { ArrowDown, TriangleAlert, X } from 'lucide-react'
import type { PredictionRecord } from '../types/prediction'
import { formatDH } from '../utils/format'

export default function PredictionResult({ record, onClose }: { record: PredictionRecord; onClose: () => void }) {
  return (
    <section aria-live="polite" aria-label="Résultat de l'estimation" className="pop-in relative rounded-3xl border border-forest/15 bg-white p-5 shadow-[0_12px_40px_rgba(31,77,58,0.15)]">
      <button type="button" onClick={onClose} aria-label="Fermer le résultat" className="absolute right-2 top-2 grid size-10 place-items-center rounded-full text-muted hover:bg-sand">
        <X size={18} />
      </button>
      <p className="text-sm font-medium text-muted">Prix estimé</p>
      <p className="mt-1 text-5xl font-extrabold tracking-tight text-forest sm:text-6xl">{formatDH(record.predictedPrice)}</p>
      <p className="mt-2 text-sm text-muted">Prix estimé selon les caractéristiques renseignées.</p>
      <p className="mt-1 text-xs text-muted">Estimation du modèle de régression polynomiale, à titre indicatif.</p>

      <div role="note" className="mt-4 flex items-start gap-2 rounded-2xl border border-amber-300 bg-amber-50 p-3 text-sm text-amber-900">
        <TriangleAlert size={18} className="mt-0.5 shrink-0" aria-hidden />
        <p>
          <strong>Attention :</strong> E-RRAHBA peut faire des erreurs. Ne prenez pas les résultats des prix au sérieux : ils sont donnés à titre purement indicatif.
        </p>
      </div>

      <a href="#historique" className="mt-3 inline-flex min-h-10 items-center gap-1.5 text-sm font-semibold text-forest hover:underline">
        Voir l'historique <ArrowDown size={16} aria-hidden />
      </a>
    </section>
  )
}
