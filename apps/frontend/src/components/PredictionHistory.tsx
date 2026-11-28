import type { PredictionRecord } from '../types/prediction'
import { formatDH } from '../utils/format'

const HEADERS = ['Date', 'Poids', 'Âge', 'Race', 'Sexe', 'Région', "Jours avant l'Aïd", 'Demande (indice)', 'Pluviométrie (indice)', 'Offre de cheptel', "Pouvoir d'achat (indice)"]

const fmtDate = (iso: string) =>
  new Intl.DateTimeFormat('fr-FR', { dateStyle: 'short', timeStyle: 'short' }).format(new Date(iso))

const cell = 'px-3 py-3 align-middle'

export default function PredictionHistory({ records, total }: { records: PredictionRecord[]; total: number }) {
  return (
    <section id="historique" aria-labelledby="history-title" className="scroll-mt-24 border-t border-line bg-cream px-4 py-10 sm:px-8">
      <div className="mx-auto max-w-[1600px]">
        <div className="mb-4 flex flex-wrap items-center justify-between gap-3">
          <div>
            <h2 id="history-title" className="text-2xl font-bold text-forest">Historique des estimations</h2>
            <p className="text-sm text-muted">{total} estimation{total > 1 ? 's' : ''} enregistrée{total > 1 ? 's' : ''}, la plus récente en premier.</p>
          </div>
        </div>

        <div className="overflow-x-auto rounded-2xl border border-line bg-white shadow-sm">
          <table className="w-full border-collapse text-left text-sm">
            <caption className="sr-only">Estimations précédentes</caption>
            <thead className="bg-sand text-muted">
              <tr>
                {/* Price comes first and stays pinned on the left, so it is always visible without scrolling. */}
                <th scope="col" className={`sticky left-0 z-10 whitespace-nowrap bg-sand font-semibold text-forest shadow-[2px_0_0_0_rgba(0,0,0,0.06)] ${cell}`}>Prix estimé</th>
                {HEADERS.map((h) => <th key={h} scope="col" className={`min-w-[5.5rem] font-semibold leading-tight ${cell}`}>{h}</th>)}
              </tr>
            </thead>
            <tbody>
              {records.map((r) => (
                <tr key={r.id} className="group border-t border-line/70 hover:bg-cream">
                  <td className={`sticky left-0 z-10 whitespace-nowrap bg-white font-bold text-forest shadow-[2px_0_0_0_rgba(0,0,0,0.06)] group-hover:bg-cream ${cell}`}>{formatDH(r.predictedPrice)}</td>
                  <td className={`whitespace-nowrap ${cell}`}>{fmtDate(r.createdAt)}</td>
                  <td className={`whitespace-nowrap ${cell}`}>{r.weightKg} kg</td>
                  <td className={`whitespace-nowrap ${cell}`}>{r.ageMonths} mois</td>
                  <td className={cell}>{r.breed}</td>
                  <td className={cell}>{r.gender}</td>
                  <td className={cell}>{r.region}</td>
                  <td className={`whitespace-nowrap ${cell}`}>{r.daysBeforeEid} j</td>
                  <td className={cell}>{r.demandIndex}</td>
                  <td className={cell}>{r.rainfallIndex}</td>
                  <td className={cell}>{r.livestockSupply}</td>
                  <td className={cell}>{r.purchasingPower}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </section>
  )
}
