export default function Home() {
  return (
    <div className="mx-auto max-w-6xl px-4 py-16">
      {/* Hero */}
      <section className="text-center">
        <h1 className="text-5xl font-extrabold leading-tight text-heritage-900 md:text-6xl">
          Discover Tunisia&apos;s Heritage
          <br />
          <span className="text-heritage-500">with AI</span>
        </h1>
        <p className="mx-auto mt-6 max-w-2xl text-lg text-heritage-700/80">
          Personalized itineraries, AI-powered heritage stories, and sustainable
          travel — all in one companion. Explore 3,000 years of history
          intelligently.
        </p>
        <div className="mt-8 flex justify-center gap-4">
          <a
            href="/itinerary"
            className="rounded-full bg-heritage-500 px-8 py-3 text-lg font-semibold text-white shadow-lg hover:bg-heritage-600 transition-all hover:shadow-xl"
          >
            🗺️ Plan My Trip
          </a>
          <a
            href="/map"
            className="rounded-full border-2 border-heritage-300 px-8 py-3 text-lg font-semibold text-heritage-700 hover:border-heritage-500 transition-all"
          >
            🔍 Explore Map
          </a>
        </div>
      </section>

      {/* Features */}
      <section className="mt-24 grid gap-8 md:grid-cols-3">
        <div className="rounded-2xl border border-heritage-200 bg-white p-6 shadow-sm">
          <div className="text-3xl">🤖</div>
          <h3 className="mt-3 text-lg font-bold text-heritage-800">
            AI Heritage Stories
          </h3>
          <p className="mt-2 text-sm text-heritage-600">
            Point at any monument and get a personalized narration powered by
            RAG over trusted sources (Wikipedia, UNESCO, local archives).
          </p>
        </div>
        <div className="rounded-2xl border border-heritage-200 bg-white p-6 shadow-sm">
          <div className="text-3xl">🗺️</div>
          <h3 className="mt-3 text-lg font-bold text-heritage-800">
            Smart Itineraries
          </h3>
          <p className="mt-2 text-sm text-heritage-600">
            Tell us your interests, time, and budget. Our AI plans the optimal
            route across heritage sites, museums, and hidden gems.
          </p>
        </div>
        <div className="rounded-2xl border border-heritage-200 bg-white p-6 shadow-sm">
          <div className="text-3xl">🌿</div>
          <h3 className="mt-3 text-lg font-bold text-heritage-800">
            Sustainability Score
          </h3>
          <p className="mt-2 text-sm text-heritage-600">
            Every itinerary shows its CO₂ footprint with transparent scoring and
            actionable tips to travel greener.
          </p>
        </div>
      </section>

      {/* Stats */}
      <section className="mt-20 rounded-2xl bg-heritage-800 p-10 text-center text-white">
        <div className="grid gap-8 md:grid-cols-4">
          <div>
            <div className="text-3xl font-bold">8+</div>
            <div className="mt-1 text-sm text-heritage-200">UNESCO Sites</div>
          </div>
          <div>
            <div className="text-3xl font-bold">100+</div>
            <div className="mt-1 text-sm text-heritage-200">Heritage POIs</div>
          </div>
          <div>
            <div className="text-3xl font-bold">3</div>
            <div className="mt-1 text-sm text-heritage-200">Languages</div>
          </div>
          <div>
            <div className="text-3xl font-bold">0 kg</div>
            <div className="mt-1 text-sm text-heritage-200">
              CO₂ Walking Tours
            </div>
          </div>
        </div>
      </section>
    </div>
  );
}
