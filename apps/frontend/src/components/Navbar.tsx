import { useState } from 'react'
import { NavLink } from 'react-router-dom'
import { ChartColumnIncreasing, CircleHelp, House, Menu, X } from 'lucide-react'
import logo from '../assets/logo.png'

const LINKS = [
  { to: '/', label: 'Accueil', icon: House },
  { to: '/about', label: 'À propos', icon: ChartColumnIncreasing },
  { to: '/faq', label: 'FAQ', icon: CircleHelp },
]

export default function Navbar() {
  const [open, setOpen] = useState(false)

  return (
    <header className="sticky top-0 z-30 border-b border-line bg-cream/95 backdrop-blur">
      <div className="mx-auto flex h-[4.5rem] max-w-[1600px] items-center gap-6 px-4 sm:px-8">
        <NavLink to="/" onClick={() => setOpen(false)} aria-label="E-RRAHBA — accueil" className="shrink-0">
          <img src={logo} alt="E-RRAHBA" className="h-12 w-auto mix-blend-multiply sm:h-14" />
        </NavLink>

        <span className="hidden h-10 w-px bg-line md:block" aria-hidden />

        <nav aria-label="Navigation principale" className="hidden items-center gap-2 md:flex">
          {LINKS.map(({ to, label, icon: Icon }) => (
            <NavLink
              key={to}
              to={to}
              end={to === '/'}
              className={({ isActive }) =>
                `flex items-center gap-2 border-b-2 px-3 py-2 text-[15px] font-medium transition-colors ${
                  isActive ? 'border-forest text-forest' : 'border-transparent text-muted hover:text-forest'
                }`
              }
            >
              <Icon size={20} aria-hidden />
              {label}
            </NavLink>
          ))}
        </nav>

        <p dir="rtl" lang="ar" className="ml-auto hidden font-arabic text-lg font-bold italic text-forest xl:block">
          عرف ثمن خروفك قبل ما تشريه!
        </p>

        <button
          type="button"
          className="ml-auto grid size-11 place-items-center rounded-xl text-forest hover:bg-sand md:hidden"
          aria-expanded={open}
          aria-controls="mobile-menu"
          aria-label={open ? 'Fermer le menu' : 'Ouvrir le menu'}
          onClick={() => setOpen((o) => !o)}
        >
          {open ? <X /> : <Menu />}
        </button>
      </div>

      {open && (
        <nav id="mobile-menu" aria-label="Navigation mobile" className="border-t border-line bg-cream px-4 py-2 md:hidden">
          {LINKS.map(({ to, label, icon: Icon }) => (
            <NavLink
              key={to}
              to={to}
              end={to === '/'}
              onClick={() => setOpen(false)}
              className={({ isActive }) =>
                `flex min-h-12 items-center gap-3 rounded-xl px-3 font-medium ${
                  isActive ? 'bg-sand text-forest' : 'text-muted'
                }`
              }
            >
              <Icon size={20} aria-hidden />
              {label}
            </NavLink>
          ))}
        </nav>
      )}
    </header>
  )
}
