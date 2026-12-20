import { Link } from "react-router-dom";
import { ArrowRight, Bug, Compass, Map, Users, Sparkles, GitPullRequest, Star, Terminal } from "lucide-react";

const features = [
  {
    icon: Compass,
    title: "Project Explorer",
    description: "Search live GitHub repositories by language, stars, and recent activity. Save projects to your collection.",
    to: "/explore",
  },
  {
    icon: Sparkles,
    title: "Rule-Based Matching",
    description: "Deterministic repository recommendations based on your languages, skills, and experience—with clear reasons.",
    to: "/explore",
  },
  {
    icon: Bug,
    title: "Beginner Issue Finder",
    description: "Discover real 'good first issue' and 'help wanted' tickets across GitHub and bookmark them.",
    to: "/issues",
  },
  {
    icon: Map,
    title: "Learning Roadmap",
    description: "Master the 10-step open-source workflow from forking and branching to responding to code reviews.",
    to: "/roadmap",
  },
  {
    icon: Users,
    title: "Mentor Connect",
    description: "Browse experienced open-source mentors, send mentorship requests, and track request status.",
    to: "/mentors",
  },
  {
    icon: GitPullRequest,
    title: "Personal Dashboard",
    description: "Track your saved repositories, bookmarked issues, roadmap completion, and mentorship requests in one place.",
    to: "/dashboard",
  },
];

export default function LandingPage() {
  return (
    <div className="space-y-16 py-6">
      <section className="grid items-center gap-10 lg:grid-cols-12">
        <div className="space-y-6 lg:col-span-7">
          <div className="inline-flex items-center gap-2 rounded-full border border-blue-200 bg-blue-50 px-3 py-1 font-mono text-xs font-medium text-blue-700">
            <span className="h-2 w-2 rounded-full bg-blue-600" />
            Open Source Collaboration &amp; Mentorship
          </div>
          <h1 className="text-4xl font-bold tracking-tight text-slate-900 sm:text-5xl lg:leading-[1.12]">
            Ship your first{" "}
            <span className="text-blue-600">open-source PR</span>{" "}
            with confidence.
          </h1>
          <p className="max-w-xl text-base leading-relaxed text-slate-600 sm:text-lg">
            DevBridge connects beginner developers with welcoming GitHub repositories,
            real <code className="rounded bg-slate-200/70 px-1.5 py-0.5 font-mono text-sm text-slate-800">good first issue</code>{" "}
            tickets, a 10-step contribution roadmap, and experienced mentors.
          </p>
          <div className="flex flex-wrap items-center gap-3 pt-1">
            <Link
              to="/explore"
              className="inline-flex items-center gap-2 rounded-lg bg-blue-600 px-5 py-2.5 text-sm font-semibold text-white shadow-sm transition-colors hover:bg-blue-700"
            >
              Explore Projects
              <ArrowRight className="h-4 w-4" />
            </Link>
            <Link
              to="/issues"
              className="inline-flex items-center gap-2 rounded-lg border border-slate-300 bg-white px-5 py-2.5 text-sm font-semibold text-slate-700 shadow-sm transition-colors hover:bg-slate-50"
            >
              Browse Good First Issues
            </Link>
          </div>
        </div>

        <div className="lg:col-span-5">
          <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-lg">
            <div className="flex items-center justify-between border-b border-slate-100 pb-3">
              <div className="flex items-center gap-2 font-mono text-xs font-medium text-slate-500">
                <Terminal className="h-4 w-4 text-blue-600" />
                devbridge-matcher · live
              </div>
              <span className="rounded-full bg-emerald-50 px-2.5 py-0.5 font-mono text-xs font-semibold text-emerald-700">
                92% match
              </span>
            </div>
            <div className="mt-4 space-y-3">
              <div className="rounded-xl border border-slate-200 bg-slate-50 p-3.5">
                <div className="flex items-center justify-between">
                  <span className="font-mono text-sm font-semibold text-slate-900">tiangolo/fastapi</span>
                  <span className="flex items-center gap-1 font-mono text-xs font-medium text-amber-600">
                    <Star className="h-3.5 w-3.5 fill-amber-400 text-amber-500" /> 79.4k
                  </span>
                </div>
                <p className="mt-1.5 text-xs text-slate-600">
                  Matches your language (Python) &amp; skills (FastAPI, REST)
                </p>
              </div>
              <div className="rounded-xl border border-slate-200 bg-slate-50 p-3.5">
                <div className="flex items-center justify-between">
                  <span className="text-xs font-semibold text-slate-800">Add unit tests for auth route</span>
                  <span className="rounded-full border border-emerald-200 bg-emerald-50 px-2 py-0.5 font-mono text-[10px] font-medium text-emerald-700">
                    good first issue
                  </span>
                </div>
                <div className="mt-2 flex items-center justify-between font-mono text-[11px] text-slate-500">
                  <span>Step 8/10 · Running Tests</span>
                  <span className="font-semibold text-blue-600">Ready to claim</span>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      <section className="space-y-6">
        <div className="border-b border-slate-200 pb-4">
          <h2 className="text-2xl font-bold tracking-tight text-slate-900">Everything you need to contribute</h2>
          <p className="mt-1 text-sm text-slate-600">Built around real GitHub workflows—no fake metrics.</p>
        </div>
        <div className="grid gap-5 sm:grid-cols-2 lg:grid-cols-3">
          {features.map(({ icon: Icon, title, description, to }) => (
            <Link
              key={title}
              to={to}
              className="group rounded-xl border border-slate-200 bg-white p-6 shadow-sm transition-all hover:border-blue-300 hover:shadow-md"
            >
              <div className="mb-4 flex h-10 w-10 items-center justify-center rounded-lg bg-blue-50 text-blue-600 group-hover:bg-blue-600 group-hover:text-white">
                <Icon className="h-5 w-5" />
              </div>
              <h3 className="text-base font-semibold text-slate-900">{title}</h3>
              <p className="mt-1.5 text-sm leading-relaxed text-slate-600">{description}</p>
            </Link>
          ))}
        </div>
      </section>
    </div>
  );
}
