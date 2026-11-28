import FAQAccordion from '../components/FAQAccordion'
import { FAQ_ITEMS } from '../data/faqData'

export default function FAQ() {
  return (
    <section className="mx-auto max-w-3xl px-4 py-8 sm:px-8 sm:py-12">
      <h1 className="text-3xl font-extrabold tracking-tight text-forest sm:text-4xl">Questions fréquentes</h1>
      <p className="mb-6 mt-2 text-muted">Les réponses courtes sur E-RRAHBA et sur ses estimations de prix.</p>
      <FAQAccordion items={FAQ_ITEMS} />
    </section>
  )
}
