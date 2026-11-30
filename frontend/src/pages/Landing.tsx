
import { Link } from 'react-router-dom'

import {
  ScanSearch,
  ArrowRight,
  Search,
  ShieldCheck,
  Image,
  MessageSquare,
  Package,
  Brain,
} from 'lucide-react'

import { motion } from 'motion/react'

import ThemeSelector from '../components/ui/ThemeSelector'
import { useAuth } from '../contexts/AuthContext'

const features = [
  {
    icon: ScanSearch,
    title: 'Intelligent matching',
    description:
      'Automatically discover potential matches between lost and found items.',
  },
  {
    icon: Image,
    title: 'Visual search',
    description:
      'Upload a photograph and discover visually similar belongings.',
  },
  {
    icon: Search,
    title: 'Semantic search',
    description:
      'Search using natural language instead of exact keywords.',
  },
  {
    icon: ShieldCheck,
    title: 'Ownership verification',
    description:
      'Verify ownership through private questions and secure claims.',
  },
  {
    icon: MessageSquare,
    title: 'Private communication',
    description:
      'Arrange item handovers without publicly sharing contact details.',
  },
  {
    icon: Package,
    title: 'Campus-wide recovery',
    description:
      'Keep lost and found activity organized in one central platform.',
  },
]

export default function Landing() {
  const { user } = useAuth()

  return (
    <div className="min-h-screen">

      <header className="border-b border-[var(--border)]
                         bg-[var(--surface)]">
        <div className="max-w-7xl mx-auto px-5 py-4
                        flex flex-wrap items-center
                        justify-between gap-4">

          <Link to="/" className="flex items-center gap-2">
            <div className="bg-[var(--primary)] text-white
                            p-2.5 rounded-xl">
              <ScanSearch size={24} />
            </div>
            <span className="text-xl font-bold">ReFind</span>
          </Link>

          <div className="flex flex-wrap items-center gap-3">
            <ThemeSelector />

            <Link
              to={user ? '/dashboard' : '/login'}
              className="btn btn-primary"
            >
              {user ? 'Dashboard' : 'Sign in'}
              <ArrowRight size={16} />
            </Link>
          </div>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-5">

        <motion.section
          initial={{ opacity: 0, y: 15 }}
          animate={{ opacity: 1, y: 0 }}
          className="text-center py-20 md:py-28"
        >

          <div className="inline-flex items-center gap-2
                          rounded-full px-4 py-2 text-sm
                          bg-[var(--primary-soft)]
                          text-[var(--primary-text)] mb-7">
            <Brain size={17} />
            Powered by multimodal machine learning
          </div>

          <h1 className="text-5xl md:text-7xl font-bold
                         tracking-tight leading-tight">
            Lost something?
            <br />

            <span className="text-[var(--primary-text)]">
              Find it smarter.
            </span>
          </h1>

          <p className="muted max-w-2xl mx-auto
                        text-lg leading-relaxed mt-6">
            ReFind connects lost and found belongings across
            your campus using visual similarity, semantic
            understanding and secure ownership verification.
          </p>

          <div className="flex flex-wrap justify-center
                          gap-3 mt-9">

            <Link
              to={user ? '/dashboard' : '/register'}
              className="btn btn-primary"
            >
              Get started
              <ArrowRight size={18} />
            </Link>

            <a
              href="#how-it-works"
              className="btn btn-secondary"
            >
              How it works
            </a>

          </div>
        </motion.section>

        <section className="pb-20">

          <h2 className="text-3xl font-bold text-center">
            More than a lost and found board
          </h2>

          <p className="muted text-center mt-3 mb-9">
            Designed to make campus item recovery easier.
          </p>

          <div className="grid sm:grid-cols-2
                          lg:grid-cols-3 gap-5">

            {features.map(({ icon: Icon, title, description }) => (
              <div className="card" key={title}>

                <div className="inline-flex p-3 rounded-xl
                                bg-[var(--primary-soft)]
                                text-[var(--primary-text)]">
                  <Icon size={24} />
                </div>

                <h3 className="font-semibold text-lg mt-5">
                  {title}
                </h3>

                <p className="muted text-sm leading-relaxed mt-2">
                  {description}
                </p>
              </div>
            ))}
          </div>
        </section>

        <section id="how-it-works" className="pb-20">

          <h2 className="text-3xl font-bold text-center mb-10">
            How ReFind works
          </h2>

          <div className="grid md:grid-cols-3 gap-5">

            {[
              [
                '01',
                'Report an item',
                'Describe your lost or found item and optionally upload a photograph.',
              ],
              [
                '02',
                'Discover matches',
                'Our ML engine compares images, descriptions and contextual details.',
              ],
              [
                '03',
                'Verify and recover',
                'Submit an ownership claim, communicate privately and confirm recovery.',
              ],
            ].map(([number, title, description]) => (
              <div className="card" key={number}>
                <span className="text-4xl font-bold
                                 text-[var(--primary-text)]">
                  {number}
                </span>

                <h3 className="font-semibold text-lg mt-4">
                  {title}
                </h3>

                <p className="muted text-sm mt-2">
                  {description}
                </p>
              </div>
            ))}
          </div>
        </section>
      </main>

      <footer className="border-t border-[var(--border)]
                         py-8 px-5 text-center">
        <p className="font-semibold">ReFind</p>

        <p className="muted text-sm mt-2">
          Find what matters. Recover what is yours.
        </p>
      </footer>

    </div>
  )
}
