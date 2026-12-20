import { useEffect, useState } from "react";
import { Search, ExternalLink, Bookmark, MessageSquare } from "lucide-react";
import { issuesAPI } from "../services/api";
import { useAuth } from "../context/AuthContext";

const LABELS = ["good first issue", "help wanted", "documentation", "bug"];

export default function IssuesPage() {
  const { user } = useAuth();
  const [query, setQuery] = useState("");
  const [language, setLanguage] = useState("");
  const [label, setLabel] = useState("good first issue");
  const [issues, setIssues] = useState([]);
  const [bookmarkedIds, setBookmarkedIds] = useState(new Set());
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const fetchIssues = async () => {
    setLoading(true);
    setError("");
    try {
      const res = await issuesAPI.search({
        query,
        language: language || undefined,
        label,
      });
      setIssues(res.data.items || []);
    } catch (err) {
      setError(err.response?.data?.detail || "Failed to fetch beginner issues.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchIssues();
    if (user) {
      issuesAPI.getBookmarks().then((res) => {
        setBookmarkedIds(new Set((res.data.items || []).map((i) => i.issue_id)));
      }).catch(() => {});
    }
  }, [user]);

  const toggleBookmark = async (issue) => {
    if (!user) return;
    try {
      if (bookmarkedIds.has(issue.issue_id)) {
        await issuesAPI.removeBookmark(issue.issue_id);
        setBookmarkedIds((prev) => {
          const next = new Set(prev);
          next.delete(issue.issue_id);
          return next;
        });
      } else {
        await issuesAPI.bookmark(issue);
        setBookmarkedIds((prev) => new Set(prev).add(issue.issue_id));
      }
    } catch {
      // ignore duplicate
    }
  };

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-3xl font-bold tracking-tight text-slate-900">Beginner Issue Finder</h1>
        <p className="mt-1 text-sm text-slate-600">
          Discover real <code className="rounded bg-blue-50 px-1.5 py-0.5 font-mono text-xs text-blue-700">good first issue</code> and{" "}
          <code className="rounded bg-blue-50 px-1.5 py-0.5 font-mono text-xs text-blue-700">help wanted</code> tickets on GitHub.
        </p>
      </div>

      <form
        onSubmit={(e) => {
          e.preventDefault();
          fetchIssues();
        }}
        className="grid gap-3 rounded-xl border border-slate-200 bg-white p-4 shadow-sm sm:grid-cols-4"
      >
        <div className="relative">
          <Search className="absolute left-3 top-2.5 h-4 w-4 text-slate-400" />
          <input
            type="text"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Keyword (e.g., tests, docs)"
            className="w-full rounded-lg border border-slate-300 bg-slate-50 py-2 pl-9 pr-3 text-sm text-slate-900 placeholder-slate-400 focus:border-blue-500 focus:bg-white focus:outline-none"
          />
        </div>
        <select
          value={label}
          onChange={(e) => setLabel(e.target.value)}
          className="rounded-lg border border-slate-300 bg-slate-50 px-3 py-2 text-sm text-slate-900 focus:border-blue-500 focus:bg-white focus:outline-none"
        >
          {LABELS.map((lbl) => (
            <option key={lbl} value={lbl}>GitHub Label: {lbl}</option>
          ))}
        </select>
        <input
          type="text"
          value={language}
          onChange={(e) => setLanguage(e.target.value)}
          placeholder="Language (e.g., Python)"
          className="rounded-lg border border-slate-300 bg-slate-50 px-3 py-2 text-sm text-slate-900 placeholder-slate-400 focus:border-blue-500 focus:bg-white focus:outline-none"
        />
        <button
          type="submit"
          className="rounded-lg bg-blue-600 px-4 py-2 text-sm font-semibold text-white hover:bg-blue-700"
        >
          Find Issues
        </button>
      </form>

      {error && (
        <div className="rounded-lg border border-rose-200 bg-rose-50 p-4 text-sm text-rose-700">
          {error}
        </div>
      )}

      {loading ? (
        <div className="space-y-3">
          {[...Array(5)].map((_, i) => (
            <div key={i} className="h-28 animate-pulse rounded-xl border border-slate-200 bg-white" />
          ))}
        </div>
      ) : issues.length === 0 ? (
        <div className="rounded-xl border border-slate-200 bg-white p-10 text-center text-sm text-slate-500">
          No open issues matched your filters.
        </div>
      ) : (
        <div className="space-y-3">
          {issues.map((issue) => {
            const isBookmarked = bookmarkedIds.has(issue.issue_id);
            return (
              <div
                key={issue.issue_id}
                className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm transition-all hover:border-blue-300 hover:shadow-md"
              >
                <div className="flex items-start justify-between gap-4">
                  <div className="space-y-1">
                    <div className="font-mono text-xs text-slate-500">{issue.repository}</div>
                    <a
                      href={issue.html_url}
                      target="_blank"
                      rel="noreferrer"
                      className="inline-flex items-center gap-1.5 text-base font-semibold text-slate-900 hover:text-blue-600"
                    >
                      {issue.title}
                      <ExternalLink className="h-3.5 w-3.5 text-slate-400" />
                    </a>
                  </div>
                  {user && (
                    <button
                      onClick={() => toggleBookmark(issue)}
                      className={`rounded-lg p-2 transition-colors ${
                        isBookmarked
                          ? "bg-blue-50 text-blue-600"
                          : "text-slate-400 hover:bg-slate-100 hover:text-slate-700"
                      }`}
                      title={isBookmarked ? "Remove bookmark" : "Bookmark issue"}
                    >
                      <Bookmark className="h-4 w-4" fill={isBookmarked ? "currentColor" : "none"} />
                    </button>
                  )}
                </div>

                {issue.body_preview && (
                  <p className="mt-2 text-sm text-slate-600">{issue.body_preview}</p>
                )}

                <div className="mt-4 flex flex-wrap items-center justify-between gap-3 border-t border-slate-100 pt-3">
                  <div className="flex flex-wrap gap-1.5">
                    {issue.labels?.map((lbl) => (
                      <span
                        key={lbl.name}
                        className="rounded-full border border-slate-200 bg-slate-100 px-2.5 py-0.5 font-mono text-[11px] font-medium text-slate-700"
                      >
                        {lbl.name}
                      </span>
                    ))}
                  </div>
                  <div className="flex items-center gap-3 font-mono text-xs text-slate-500">
                    <span className="flex items-center gap-1">
                      <MessageSquare className="h-3.5 w-3.5" />
                      {issue.comments}
                    </span>
                    <span className="rounded-full bg-emerald-50 px-2.5 py-0.5 font-medium text-emerald-700">
                      {issue.state}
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
