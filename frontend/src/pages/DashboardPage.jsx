import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { Bookmark, Bug, Map, Users, ExternalLink } from "lucide-react";
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer } from "recharts";
import { dashboardAPI } from "../services/api";

export default function DashboardPage() {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    dashboardAPI
      .getSummary()
      .then((res) => setData(res.data))
      .finally(() => setLoading(false));
  }, []);

  if (loading) {
    return <div className="py-12 text-center text-sm text-slate-500">Loading your dashboard...</div>;
  }

  if (!data) {
    return <div className="py-12 text-center text-sm text-rose-600">Could not load dashboard.</div>;
  }

  const { stats, saved_repositories, bookmarked_issues } = data;
  const chartData = [
    { name: "Saved Repos", count: stats.saved_repositories_count },
    { name: "Bookmarked Issues", count: stats.bookmarked_issues_count },
    { name: "Lessons Done", count: stats.completed_lessons_count },
    { name: "Mentor Requests", count: stats.mentorship_requests_count },
  ];

  return (
    <div className="space-y-8">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-3xl font-bold tracking-tight text-slate-900">
            Welcome, {data.user.name}
          </h1>
          <p className="mt-1 text-sm text-slate-600">Your genuine open-source activity and saved items.</p>
        </div>
        <Link
          to="/profile"
          className="rounded-lg border border-slate-300 bg-white px-4 py-2 text-sm font-medium text-slate-700 shadow-sm hover:bg-slate-50"
        >
          Edit Profile &amp; Skills
        </Link>
      </div>

      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
          <div className="flex items-center justify-between text-slate-500">
            <span className="text-xs font-semibold uppercase tracking-wider">Saved Repos</span>
            <Bookmark className="h-4 w-4 text-blue-600" />
          </div>
          <div className="mt-2 font-mono text-2xl font-bold text-slate-900">{stats.saved_repositories_count}</div>
        </div>
        <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
          <div className="flex items-center justify-between text-slate-500">
            <span className="text-xs font-semibold uppercase tracking-wider">Bookmarked Issues</span>
            <Bug className="h-4 w-4 text-emerald-600" />
          </div>
          <div className="mt-2 font-mono text-2xl font-bold text-slate-900">{stats.bookmarked_issues_count}</div>
        </div>
        <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
          <div className="flex items-center justify-between text-slate-500">
            <span className="text-xs font-semibold uppercase tracking-wider">Roadmap</span>
            <Map className="h-4 w-4 text-amber-600" />
          </div>
          <div className="mt-2 font-mono text-2xl font-bold text-slate-900">{stats.roadmap_percentage}%</div>
        </div>
        <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
          <div className="flex items-center justify-between text-slate-500">
            <span className="text-xs font-semibold uppercase tracking-wider">Mentor Requests</span>
            <Users className="h-4 w-4 text-indigo-600" />
          </div>
          <div className="mt-2 font-mono text-2xl font-bold text-slate-900">{stats.mentorship_requests_count}</div>
        </div>
      </div>

      <div className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm">
        <h2 className="mb-4 text-base font-semibold text-slate-900">Activity Overview</h2>
        <div className="h-56 w-full">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={chartData}>
              <XAxis dataKey="name" stroke="#64748b" fontSize={12} />
              <YAxis stroke="#64748b" fontSize={12} allowDecimals={false} />
              <Tooltip
                contentStyle={{ backgroundColor: "#ffffff", borderColor: "#e2e8f0", color: "#0f172a" }}
              />
              <Bar dataKey="count" fill="#2563eb" radius={[4, 4, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      <div className="grid gap-6 md:grid-cols-2">
        <div className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm">
          <h2 className="mb-4 text-base font-semibold text-slate-900">Saved Repositories</h2>
          {saved_repositories.length === 0 ? (
            <p className="text-sm text-slate-500">
              No saved repositories yet.{" "}
              <Link to="/explore" className="font-medium text-blue-600 hover:underline">Explore projects</Link>.
            </p>
          ) : (
            <ul className="space-y-2.5">
              {saved_repositories.map((repo) => (
                <li key={repo.repo_id} className="flex items-center justify-between rounded-lg border border-slate-200 bg-slate-50 p-3">
                  <a href={repo.html_url} target="_blank" rel="noreferrer" className="flex items-center gap-1.5 text-sm font-medium text-blue-600 hover:underline">
                    {repo.full_name}
                    <ExternalLink className="h-3.5 w-3.5" />
                  </a>
                  <span className="font-mono text-xs text-slate-500">{repo.language}</span>
                </li>
              ))}
            </ul>
          )}
        </div>

        <div className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm">
          <h2 className="mb-4 text-base font-semibold text-slate-900">Bookmarked Issues</h2>
          {bookmarked_issues.length === 0 ? (
            <p className="text-sm text-slate-500">
              No bookmarked issues yet.{" "}
              <Link to="/issues" className="font-medium text-blue-600 hover:underline">Find beginner issues</Link>.
            </p>
          ) : (
            <ul className="space-y-2.5">
              {bookmarked_issues.map((issue) => (
                <li key={issue.issue_id} className="rounded-lg border border-slate-200 bg-slate-50 p-3">
                  <a href={issue.html_url} target="_blank" rel="noreferrer" className="flex items-center gap-1.5 text-sm font-medium text-blue-600 hover:underline">
                    {issue.title}
                    <ExternalLink className="h-3.5 w-3.5 shrink-0" />
                  </a>
                  <div className="mt-1 font-mono text-xs text-slate-500">{issue.repository}</div>
                </li>
              ))}
            </ul>
          )}
        </div>
      </div>
    </div>
  );
}
