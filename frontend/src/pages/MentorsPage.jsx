import { useEffect, useState } from "react";
import { UserPlus, Send, Check, X, Info } from "lucide-react";
import { mentorsAPI } from "../services/api";
import { useAuth } from "../context/AuthContext";

export default function MentorsPage() {
  const { user } = useAuth();
  const [mentors, setMentors] = useState([]);
  const [requests, setRequests] = useState({ incoming: [], outgoing: [] });
  const [showBecomeMentor, setShowBecomeMentor] = useState(false);
  const [mentorForm, setMentorForm] = useState({
    headline: "",
    bio: "",
    skills: "",
    expertise_areas: "",
    languages: "",
  });
  const [requestTarget, setRequestTarget] = useState(null);
  const [requestForm, setRequestForm] = useState({ goal: "", message: "" });
  const [feedback, setFeedback] = useState("");

  const loadData = async () => {
    const res = await mentorsAPI.list({});
    setMentors(res.data.items || []);
    if (user) {
      const reqRes = await mentorsAPI.getMyRequests();
      setRequests(reqRes.data);
    }
  };

  useEffect(() => {
    loadData();
  }, [user]);

  const handleCreateMentorProfile = async (e) => {
    e.preventDefault();
    await mentorsAPI.upsertProfile({
      headline: mentorForm.headline,
      bio: mentorForm.bio,
      skills: mentorForm.skills.split(",").map((s) => s.trim()).filter(Boolean),
      expertise_areas: mentorForm.expertise_areas.split(",").map((s) => s.trim()).filter(Boolean),
      languages: mentorForm.languages.split(",").map((s) => s.trim()).filter(Boolean),
      is_available: true,
    });
    setShowBecomeMentor(false);
    setFeedback("Mentor profile saved!");
    loadData();
  };

  const handleSendRequest = async (e) => {
    e.preventDefault();
    await mentorsAPI.sendRequest({
      mentor_user_id: requestTarget.user_id,
      goal: requestForm.goal,
      message: requestForm.message,
    });
    setRequestTarget(null);
    setRequestForm({ goal: "", message: "" });
    setFeedback("Mentorship request sent!");
    loadData();
  };

  const handleRespond = async (requestId, status) => {
    await mentorsAPI.respondRequest(requestId, status);
    loadData();
  };

  return (
    <div className="space-y-8">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-3xl font-bold tracking-tight text-slate-900">Mentor Connect</h1>
          <p className="mt-1 text-sm text-slate-600">
            Connect with experienced open-source contributors for guidance and code review tips.
          </p>
        </div>
        {user && (
          <button
            onClick={() => setShowBecomeMentor(!showBecomeMentor)}
            className="inline-flex items-center gap-2 rounded-lg bg-blue-600 px-4 py-2 text-sm font-semibold text-white hover:bg-blue-700"
          >
            <UserPlus className="h-4 w-4" />
            {showBecomeMentor ? "Close Form" : "Become a Mentor"}
          </button>
        )}
      </div>

      <div className="flex items-start gap-2.5 rounded-lg border border-blue-200 bg-blue-50 p-3.5 text-xs text-blue-800">
        <Info className="mt-0.5 h-4 w-4 shrink-0 text-blue-600" />
        <span>
          Real-time chat is not included in this initial release. Use mentorship requests to connect and coordinate asynchronously.
        </span>
      </div>

      {feedback && (
        <div className="rounded-lg border border-emerald-200 bg-emerald-50 p-3 text-sm text-emerald-800">
          {feedback}
        </div>
      )}

      {showBecomeMentor && (
        <form onSubmit={handleCreateMentorProfile} className="space-y-4 rounded-xl border border-slate-200 bg-white p-6 shadow-sm">
          <h2 className="text-lg font-semibold text-slate-900">Your Mentor Profile</h2>
          <input
            type="text"
            required
            placeholder="Headline (e.g., Maintainer of FastAPI & Python CLI tools)"
            value={mentorForm.headline}
            onChange={(e) => setMentorForm({ ...mentorForm, headline: e.target.value })}
            className="w-full rounded-lg border border-slate-300 bg-slate-50 px-3.5 py-2 text-sm text-slate-900"
          />
          <textarea
            required
            rows={3}
            placeholder="Bio & how you can help beginners..."
            value={mentorForm.bio}
            onChange={(e) => setMentorForm({ ...mentorForm, bio: e.target.value })}
            className="w-full rounded-lg border border-slate-300 bg-slate-50 px-3.5 py-2 text-sm text-slate-900"
          />
          <div className="grid gap-3 sm:grid-cols-3">
            <input
              type="text"
              placeholder="Skills (comma-separated)"
              value={mentorForm.skills}
              onChange={(e) => setMentorForm({ ...mentorForm, skills: e.target.value })}
              className="rounded-lg border border-slate-300 bg-slate-50 px-3.5 py-2 text-sm text-slate-900"
            />
            <input
              type="text"
              placeholder="Expertise (e.g., Code Review, Testing)"
              value={mentorForm.expertise_areas}
              onChange={(e) => setMentorForm({ ...mentorForm, expertise_areas: e.target.value })}
              className="rounded-lg border border-slate-300 bg-slate-50 px-3.5 py-2 text-sm text-slate-900"
            />
            <input
              type="text"
              placeholder="Languages (e.g., Python, JS)"
              value={mentorForm.languages}
              onChange={(e) => setMentorForm({ ...mentorForm, languages: e.target.value })}
              className="rounded-lg border border-slate-300 bg-slate-50 px-3.5 py-2 text-sm text-slate-900"
            />
          </div>
          <button type="submit" className="rounded-lg bg-blue-600 px-4 py-2 text-sm font-semibold text-white hover:bg-blue-700">
            Save Mentor Profile
          </button>
        </form>
      )}

      {requestTarget && (
        <form onSubmit={handleSendRequest} className="space-y-4 rounded-xl border border-blue-200 bg-white p-6 shadow-md">
          <h2 className="text-lg font-semibold text-slate-900">Request Mentorship from {requestTarget.name}</h2>
          <input
            type="text"
            required
            placeholder="Your goal (e.g., Make my first Python PR)"
            value={requestForm.goal}
            onChange={(e) => setRequestForm({ ...requestForm, goal: e.target.value })}
            className="w-full rounded-lg border border-slate-300 bg-slate-50 px-3.5 py-2 text-sm text-slate-900"
          />
          <textarea
            required
            rows={3}
            placeholder="Introduce yourself and what you'd like help with..."
            value={requestForm.message}
            onChange={(e) => setRequestForm({ ...requestForm, message: e.target.value })}
            className="w-full rounded-lg border border-slate-300 bg-slate-50 px-3.5 py-2 text-sm text-slate-900"
          />
          <div className="flex gap-3">
            <button type="submit" className="rounded-lg bg-blue-600 px-4 py-2 text-sm font-semibold text-white hover:bg-blue-700">
              Send Request
            </button>
            <button type="button" onClick={() => setRequestTarget(null)} className="rounded-lg border border-slate-300 px-4 py-2 text-sm text-slate-700">
              Cancel
            </button>
          </div>
        </form>
      )}

      {mentors.length === 0 ? (
        <div className="rounded-xl border border-slate-200 bg-white p-10 text-center text-sm text-slate-500">
          No mentors registered yet. Be the first to create a mentor profile!
        </div>
      ) : (
        <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
          {mentors.map((mentor) => (
            <div key={mentor.id} className="flex flex-col justify-between rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
              <div>
                <h3 className="text-lg font-semibold text-slate-900">{mentor.name}</h3>
                <p className="text-sm font-medium text-blue-600">{mentor.headline}</p>
                <p className="mt-2 text-sm text-slate-600">{mentor.bio}</p>
                <div className="mt-3 flex flex-wrap gap-1.5">
                  {mentor.skills?.map((s) => (
                    <span key={s} className="rounded-md bg-slate-100 px-2 py-0.5 font-mono text-xs text-slate-700">
                      {s}
                    </span>
                  ))}
                </div>
              </div>
              {user && user.id !== mentor.user_id && (
                <button
                  onClick={() => setRequestTarget(mentor)}
                  className="mt-4 flex w-full items-center justify-center gap-1.5 rounded-lg border border-slate-300 bg-slate-50 py-2 text-sm font-medium text-slate-800 hover:bg-slate-100"
                >
                  <Send className="h-3.5 w-3.5" /> Request Mentorship
                </button>
              )}
            </div>
          ))}
        </div>
      )}

      {user && (requests.incoming.length > 0 || requests.outgoing.length > 0) && (
        <div className="grid gap-6 md:grid-cols-2">
          <div className="space-y-3 rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
            <h2 className="font-semibold text-slate-900">Incoming Requests</h2>
            {requests.incoming.length === 0 ? (
              <p className="text-sm text-slate-500">No incoming requests.</p>
            ) : (
              requests.incoming.map((req) => (
                <div key={req.id} className="rounded-lg border border-slate-200 bg-slate-50 p-3 text-sm">
                  <div className="font-medium text-slate-900">{req.mentee_name} — {req.goal}</div>
                  <p className="mt-1 text-slate-600">{req.message}</p>
                  <div className="mt-2 flex items-center justify-between">
                    <span className="font-mono text-xs uppercase text-blue-600">{req.status}</span>
                    {req.status === "pending" && (
                      <div className="flex gap-2">
                        <button onClick={() => handleRespond(req.id, "accepted")} className="rounded bg-emerald-100 p-1 text-emerald-700 hover:bg-emerald-200">
                          <Check className="h-4 w-4" />
                        </button>
                        <button onClick={() => handleRespond(req.id, "rejected")} className="rounded bg-rose-100 p-1 text-rose-700 hover:bg-rose-200">
                          <X className="h-4 w-4" />
                        </button>
                      </div>
                    )}
                  </div>
                </div>
              ))
            )}
          </div>

          <div className="space-y-3 rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
            <h2 className="font-semibold text-slate-900">Outgoing Requests</h2>
            {requests.outgoing.length === 0 ? (
              <p className="text-sm text-slate-500">No outgoing requests.</p>
            ) : (
              requests.outgoing.map((req) => (
                <div key={req.id} className="rounded-lg border border-slate-200 bg-slate-50 p-3 text-sm">
                  <div className="font-medium text-slate-900">To: {req.mentor_name}</div>
                  <div className="text-xs text-slate-600">{req.goal}</div>
                  <span className="mt-2 inline-block font-mono text-xs uppercase text-blue-600">{req.status}</span>
                </div>
              ))
            )}
          </div>
        </div>
      )}
    </div>
  );
}
