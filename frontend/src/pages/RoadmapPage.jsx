import { useEffect, useState } from "react";
import { CheckCircle2, Circle, Clock } from "lucide-react";
import { roadmapAPI } from "../services/api";
import { useAuth } from "../context/AuthContext";

export default function RoadmapPage() {
  const { user } = useAuth();
  const [lessons, setLessons] = useState([]);
  const [completed, setCompleted] = useState(new Set());
  const [percentage, setPercentage] = useState(0);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    Promise.all([
      roadmapAPI.getLessons(),
      user ? roadmapAPI.getProgress() : Promise.resolve(null),
    ])
      .then(([lessonsRes, progressRes]) => {
        setLessons(lessonsRes.data.lessons || []);
        if (progressRes) {
          setCompleted(new Set(progressRes.data.completed_lessons || []));
          setPercentage(progressRes.data.percentage || 0);
        }
      })
      .finally(() => setLoading(false));
  }, [user]);

  const toggleLesson = async (lessonId) => {
    if (!user) return;
    const nextState = !completed.has(lessonId);
    const res = await roadmapAPI.toggleLesson(lessonId, nextState);
    setCompleted(new Set(res.data.completed_lessons || []));
    setPercentage(res.data.percentage || 0);
  };

  if (loading) {
    return <div className="py-12 text-center text-sm text-slate-500">Loading roadmap...</div>;
  }

  return (
    <div className="space-y-8">
      <div className="flex flex-col justify-between gap-4 sm:flex-row sm:items-end">
        <div>
          <h1 className="text-3xl font-bold tracking-tight text-slate-900">Contribution Learning Roadmap</h1>
          <p className="mt-1 text-sm text-slate-600">
            10 practical steps to go from your first fork to getting a Pull Request merged.
          </p>
        </div>
        {user && (
          <div className="rounded-xl border border-slate-200 bg-white px-4 py-2.5 text-right shadow-sm">
            <div className="text-xs text-slate-500">Progress</div>
            <div className="font-mono text-lg font-bold text-blue-600">{percentage}%</div>
          </div>
        )}
      </div>

      {user && (
        <div className="h-2.5 w-full overflow-hidden rounded-full bg-slate-200">
          <div
            className="h-full bg-blue-600 transition-all duration-300"
            style={{ width: `${percentage}%` }}
          />
        </div>
      )}

      <div className="space-y-3">
        {lessons.map((lesson) => {
          const isDone = completed.has(lesson.id);
          return (
            <div
              key={lesson.id}
              className={`rounded-xl border p-5 shadow-sm transition-colors ${
                isDone
                  ? "border-emerald-300 bg-emerald-50/50"
                  : "border-slate-200 bg-white"
              }`}
            >
              <div className="flex items-start justify-between gap-4">
                <div className="space-y-2">
                  <div className="flex items-center gap-3 font-mono text-xs">
                    <span className="rounded-md bg-blue-50 px-2 py-0.5 font-semibold text-blue-700">
                      Step {lesson.order}
                    </span>
                    <span className="flex items-center gap-1 text-slate-500">
                      <Clock className="h-3.5 w-3.5" />
                      {lesson.estimated_minutes}m
                    </span>
                  </div>
                  <h2 className="text-lg font-semibold text-slate-900">{lesson.title}</h2>
                  <p className="text-sm text-slate-600">{lesson.summary}</p>
                  <ul className="mt-2 space-y-1 text-sm text-slate-700">
                    {lesson.key_takeaways?.map((item, i) => (
                      <li key={i}>• {item}</li>
                    ))}
                  </ul>
                </div>

                {user && (
                  <button
                    onClick={() => toggleLesson(lesson.id)}
                    className={`flex shrink-0 items-center gap-1.5 rounded-lg px-3 py-1.5 text-xs font-semibold transition-colors ${
                      isDone
                        ? "bg-emerald-100 text-emerald-800 hover:bg-emerald-200"
                        : "border border-slate-300 bg-white text-slate-700 hover:bg-slate-50"
                    }`}
                  >
                    {isDone ? (
                      <>
                        <CheckCircle2 className="h-4 w-4" /> Completed
                      </>
                    ) : (
                      <>
                        <Circle className="h-4 w-4" /> Mark Done
                      </>
                    )}
                  </button>
                )}
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}
