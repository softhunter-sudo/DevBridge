import { useEffect, useState } from "react";
import { Search, Star, GitFork, ExternalLink, Bookmark, Sparkles } from "lucide-react";
import { projectsAPI } from "../services/api";
import { useAuth } from "../context/AuthContext";

const LANGUAGES = ["", "Python", "JavaScript", "TypeScript", "Go", "Rust", "Java", "C++"];

export default function ExplorePage() {
  const { user } = useAuth();
  const [query, setQuery] = useState("good-first-issues:>1");
  const [language, setLanguage] = useState("");
  const [sort] = useState("stars");
  const [repos, setRepos] = useState([]);
  const [recommended, setRecommended] = useState([]);
  const [savedIds, setSavedIds] = useState(new Set());
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const fetchRepos = async () => {
    setLoading(true);
    setError("");
    try {
      const res = await projectsAPI.search({
        query,
        language: language || undefined,
        sort,
      });
      setRepos(res.data.items || []);
    } catch (err) {
      setError(err.response?.data?.detail || "Failed to fetch repositories from GitHub.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchRepos();
    if (user) {
      projectsAPI.getSaved().then((res) => {
        setSavedIds(new Set((res.data.items || []).map((r) => r.repo_id)));
      }).catch(() => {});
      projectsAPI.recommended().then((res) => {
        setRecommended(res.data.items || []);
      }).catch(() => {});
    }
  }, [user]);

  const handleSearch = (e) => {
    e.preventDefault();
    fetchRepos();
  };

  const toggleSave = async (repo) => {
    if (!user) return;
    try {
      if (savedIds.has(repo.repo_id)) {
        await projectsAPI.removeSaved(repo.repo_id);
        setSavedIds((prev) => {
          const next = new Set(prev);
          next.delete(repo.repo_id);
          return next;
        });
      } else {
        await projectsAPI.save(repo);
        setSavedIds((prev) => new Set(prev).add(repo.repo_id));
      }
    } catch {
      // ignore duplicate
    }
  };

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-3xl font-bold tracking-tight text-slate-900">Explore Projects</h1>
        <p className="mt-1 text-sm text-slate-600">
          Search public GitHub repositories and discover beginner-friendly codebases.
        </p>
      </div>

      <form onSubmit={handleSearch} className="grid gap-3 rounded-xl border border-slate-200 bg-white p-4 shadow-sm sm:grid-cols-4">
        <div className="relative sm:col-span-2">
          <Search className="absolute left-3 top-2.5 h-4 w-4 text-slate-400" />
          <input
            type="text"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Search repositories (e.g., fastapi, react, cli)"
            className="w-full rounded-lg border border-slate-300 bg-slate-50 py-2 pl-9 pr-3 text-sm text-slate-900 placeholder-slate-400 focus:border-blue-500 focus:bg-white focus:outline-none"
          />
        </div>
        <select
          value={language}
          onChange={(e) => setLanguage(e.target.value)}
          className="rounded-lg border border-slate-300 bg-slate-50 px-3 py-2 text-sm text-slate-900 focus:border-blue-500 focus:bg-white focus:outline-none"
        >
          <option value="">All Languages</option>
          {LANGUAGES.filter(Boolean).map((lang) => (
            <option key={lang} value={lang}>{lang}</option>
          ))}
        </select>
        <button
          type="submit"
          className="rounded-lg bg-blue-600 px-4 py-2 text-sm font-semibold text-white hover:bg-blue-700"
        >
          Search GitHub
        </button>
      </form>

      {user && recommended.length > 0 && (
        <section className="space-y-3">
          <div className="flex items-center gap-2">
            <Sparkles className="h-4 w-4 text-blue-600" />
            <h2 className="text-lg font-bold text-slate-900">Recommended for You</h2>
            <span className="rounded-full bg-blue-50 px-2.5 py-0.5 font-mono text-xs text-blue-700">
              rule-based
            </span>
          </div>
          <div className="grid gap-4 md:grid-cols-2">
            {recommended.slice(0, 4).map((repo) => (
              <div key={repo.repo_id} className="rounded-xl border border-blue-200 bg-blue-50/40 p-5 shadow-sm">
                <div className="flex items-start justify-between gap-2">
                  <a
                    href={repo.html_url}
                    target="_blank"
                    rel="noreferrer"
                    className="font-semibold text-blue-700 hover:underline"
                  >
                    {repo.full_name}
                  </a>
                  <span className="rounded-full bg-emerald-100 px-2.5 py-0.5 font-mono text-xs font-semibold text-emerald-800">
                    {repo.match_score}% match
                  </span>
                </div>
                <p className="mt-2 line-clamp-2 text-sm text-slate-600">{repo.description}</p>
                <ul className="mt-3 space-y-1 text-xs text-slate-700">
                  {repo.match_reasons?.map((reason, idx) => (
                    <li key={idx}>• {reason}</li>
                  ))}
                </ul>
              </div>
            ))}
          </div>
        </section>
      )}

      {error && (
        <div className="rounded-lg border border-rose-200 bg-rose-50 p-4 text-sm text-rose-700">
          {error}
        </div>
      )}

      {loading ? (
        <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
          {[...Array(6)].map((_, i) => (
            <div key={i} className="h-44 animate-pulse rounded-xl border border-slate-200 bg-white" />
          ))}
        </div>
      ) : repos.length === 0 ? (
        <div className="rounded-xl border border-slate-200 bg-white p-10 text-center text-sm text-slate-500">
          No repositories found. Try adjusting your search query or language filter.
        </div>
      ) : (
        <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
          {repos.map((repo) => {
            const isSaved = savedIds.has(repo.repo_id);
            return (
              <div
                key={repo.repo_id}
                className="flex flex-col justify-between rounded-xl border border-slate-200 bg-white p-5 shadow-sm transition-all hover:border-blue-300 hover:shadow-md"
              >
                <div>
                  <div className="flex items-start justify-between gap-2">
                    <a
                      href={repo.html_url}
                      target="_blank"
                      rel="noreferrer"
                      className="flex items-center gap-1.5 font-semibold text-slate-900 hover:text-blue-600"
                    >
                      <span className="truncate">{repo.full_name}</span>
                      <ExternalLink className="h-3.5 w-3.5 shrink-0 text-slate-400" />
                    </a>
                    {user && (
                      <button
                        onClick={() => toggleSave(repo)}
                        className={`rounded-lg p-1.5 transition-colors ${
                          isSaved
                            ? "bg-blue-50 text-blue-600"
                            : "text-slate-400 hover:bg-slate-100 hover:text-slate-700"
                        }`}
                        title={isSaved ? "Remove from saved" : "Save repository"}
                      >
                        <Bookmark className="h-4 w-4" fill={isSaved ? "currentColor" : "none"} />
                      </button>
                    )}
                  </div>
                  <p className="mt-2 line-clamp-3 text-sm text-slate-600">{repo.description}</p>
                </div>

                <div className="mt-4 flex items-center justify-between border-t border-slate-100 pt-3 text-xs text-slate-500">
                  <span className="rounded-md bg-slate-100 px-2 py-0.5 font-mono font-medium text-slate-700">
                    {repo.language}
                  </span>
                  <div className="flex items-center gap-3 font-mono">
                    <span className="flex items-center gap-1 text-amber-600">
                      <Star className="h-3.5 w-3.5 fill-amber-400 text-amber-500" />
                      {repo.stars.toLocaleString()}
                    </span>
                    <span className="flex items-center gap-1">
                      <GitFork className="h-3.5 w-3.5 text-slate-400" />
                      {repo.forks.toLocaleString()}
                    </span>
                  </div>
                </div>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
}
