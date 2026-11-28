import { useState } from 'react'
import { ChevronDown } from 'lucide-react'
import type { FAQItem } from '../data/faqData'

export default function FAQAccordion({ items }: { items: FAQItem[] }) {
  const [openIndex, setOpenIndex] = useState<number | null>(0)

  return (
    <div className="space-y-3">
      {items.map((item, i) => {
        const open = openIndex === i
        return (
          <div key={item.question} className="rounded-2xl border border-line bg-white/80 shadow-sm">
            <h2>
              <button
                type="button"
                id={`faq-btn-${i}`}
                aria-expanded={open}
                aria-controls={`faq-panel-${i}`}
                onClick={() => setOpenIndex(open ? null : i)}
                className="flex min-h-14 w-full items-center justify-between gap-4 px-5 py-3 text-left font-semibold text-forest"
              >
                {item.question}
                <ChevronDown size={20} aria-hidden className={`shrink-0 transition-transform duration-300 ${open ? 'rotate-180' : ''}`} />
              </button>
            </h2>
            <div
              id={`faq-panel-${i}`}
              role="region"
              aria-labelledby={`faq-btn-${i}`}
              className={`grid transition-[grid-template-rows] duration-300 ease-out ${open ? 'grid-rows-[1fr]' : 'grid-rows-[0fr]'}`}
            >
              <div className="overflow-hidden">
                <p className="px-5 pb-5 leading-relaxed text-muted">{item.answer}</p>
              </div>
            </div>
          </div>
        )
      })}
    </div>
  )
}
