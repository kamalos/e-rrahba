import { Server, Target } from 'lucide-react'
import DeveloperCard from '../components/DeveloperCard'
import { DEVELOPERS } from '../data/team'

const TECH = ['React', 'Python', 'FastAPI', 'Régression polynomiale']

export default function About() {
  return (
    <section className="mx-auto grid max-w-[1600px] gap-8 px-4 py-8 sm:px-8 lg:min-h-[calc(100dvh-4.5rem)] lg:grid-cols-2 lg:items-center lg:gap-14">
      <div>
        <p className="text-sm font-semibold text-olive">Projet universitaire de Machine Learning</p>
        <h1 className="mt-2 text-3xl font-extrabold tracking-tight text-forest sm:text-5xl">E-RRAHBA : le prix du mouton avant l'Aïd 2027</h1>
        <p className="mt-4 max-w-xl text-[17px] leading-relaxed text-muted">
          Ce projet estime le prix d'un mouton au Maroc avant l'Aïd al-Adha 2027, à partir des caractéristiques de l'animal et du contexte du marché.
        </p>

        <div className="mt-5 flex items-start gap-3">
          <Target className="mt-1 shrink-0 text-forest" size={20} aria-hidden />
          <p className="max-w-xl leading-relaxed text-ink">
            <strong>Objectif :</strong> aider les acheteurs à savoir à quel prix s'attendre avant de choisir leur khrouf.
          </p>
        </div>

        <h2 className="mt-6 font-bold text-forest">Technologies</h2>
        <ul className="mt-2 flex flex-wrap gap-2">
          {TECH.map((t) => (
            <li key={t} className="rounded-full border border-line bg-white px-4 py-1.5 text-sm font-medium text-forest">{t}</li>
          ))}
        </ul>

        <div className="mt-5 flex max-w-xl items-start gap-3 rounded-2xl bg-sand px-4 py-3 text-sm text-muted">
          <Server size={18} className="mt-0.5 shrink-0 text-olive" aria-hidden />
          Le frontend React appelle une API FastAPI, qui exécute le modèle de régression polynomiale et enregistre l'historique des estimations dans une base SQLite.
        </div>
      </div>

      <div>
        <h2 className="mb-4 text-xl font-bold text-forest">L'équipe de développement</h2>
        <div className="grid gap-4">
          {DEVELOPERS.map((d) => <DeveloperCard key={d.name} dev={d} />)}
        </div>
      </div>
    </section>
  )
}
