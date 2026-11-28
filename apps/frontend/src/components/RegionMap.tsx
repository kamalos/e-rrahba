import { MapPin } from 'lucide-react'
import mapImg from '../assets/map.png'
import { MAP_BOX, REGION_PINS } from '../data/formOptions'

interface Props { selected: string; onSelect: (region: string) => void; regions: readonly string[] }

export default function RegionMap({ selected, onSelect, regions }: Props) {
  return (
    <div className="relative w-full" style={{ aspectRatio: `${MAP_BOX.w} / ${MAP_BOX.h}` }}>
      <img
        src={mapImg}
        alt="Carte des régions du Maroc"
        className="size-full select-none object-contain mix-blend-multiply"
        draggable={false}
      />
      {Object.entries(REGION_PINS).map(([region, p]) => {
        const supported = regions.includes(region)
        const active = supported && region === selected
        return (
          <button
            key={region}
            type="button"
            title={supported ? region : `${region} — non disponible pour le modèle`}
            aria-label={region}
            disabled={!supported}
            aria-pressed={active}
            onClick={() => supported && onSelect(region)}
            style={{ left: `${((p.x - MAP_BOX.x) / MAP_BOX.w) * 100}%`, top: `${((p.y - MAP_BOX.y) / MAP_BOX.h) * 100}%` }}
            className={`group absolute z-10 grid size-8 -translate-x-1/2 -translate-y-1/2 place-items-center ${supported ? '' : 'cursor-not-allowed'}`}
          >
            <span
              className={`grid place-items-center rounded-full transition-all ${
                active
                  ? 'size-8 bg-forest text-white shadow-lg ring-4 ring-white/70'
                  : supported
                  ? 'size-3 bg-white/90 ring-2 ring-forest/40 group-hover:size-4 group-hover:bg-forest'
                  : 'size-3 bg-white/40 ring-2 ring-gray-400/60'
              }`}
            >
              {active && <MapPin size={16} aria-hidden />}
            </span>
            <span
              className={`pointer-events-none absolute bottom-full mb-1 whitespace-nowrap rounded-lg bg-forest px-2 py-1 text-xs font-medium text-white shadow transition-opacity ${
                active ? 'opacity-100' : 'opacity-0 group-hover:opacity-100 group-focus-visible:opacity-100'
              }`}
            >
              {region}
            </span>
          </button>
        )
      })}
    </div>
  )
}
