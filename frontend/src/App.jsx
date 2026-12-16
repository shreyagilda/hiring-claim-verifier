import { useEffect, useState } from "react";
import { CartesianGrid, Legend, Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { getEval, getHistory, verify } from "./api";

const STATUS = {
  supported: { label: "Supported", cls: "bg-green-100 text-green-800 border-green-300" },
  contradicted: { label: "Contradicted", cls: "bg-red-100 text-red-800 border-red-300" },
  needs_review: { label: "Needs human review", cls: "bg-amber-100 text-amber-800 border-amber-300" },
};

function Badge({ status }) {
  const s = STATUS[status];
  return <span className={`px-3 py-1 rounded-full border text-sm font-medium ${s.cls}`}>{s.label}</span>;
}

function ResultCard({ claim, verdict }) {
  return (
    <div className="bg-white rounded-xl shadow p-5 space-y-3">
      <div className="flex items-start justify-between gap-3">
        <div>
          <h3 className="font-semibold text-lg">{claim.company}</h3>
          <p className="text-gray-500 text-sm">{claim.role}</p>
        </div>
        <Badge status={verdict.status} />
      </div>
      {verdict.reasons.map((r, i) => <p key={i} className="text-sm text-gray-700">{r}</p>)}
      {verdict.flags.length > 0 && (
        <div className="flex flex-wrap gap-2">
          {verdict.flags.map((f) => (
            <span key={f} className="text-xs bg-gray-100 text-gray-600 rounded px-2 py-1">{f.replaceAll("_", " ")}</span>
          ))}
        </div>
      )}
      <details>
        <summary className="cursor-pointer text-sm text-blue-600">Evidence ({verdict.evidence.length})</summary>
        <ul className="mt-2 space-y-2">
          {verdict.evidence.map((e, i) => (
            <li key={i} className="text-xs border rounded p-2">
              <a href={e.url} target="_blank" rel="noreferrer" className="text-blue-600 break-all">{e.url}</a>
              <div className="text-gray-500 mt-1">
                {e.is_official ? "Official" : "Third-party"} · {e.job_title || "no title"} ·{" "}
                {e.is_open === null ? "open/closed unknown" : e.is_open ? "open" : "closed"} ·
                match {e.match_score.toFixed(2)} · checked {e.checked_at}
              </div>
            </li>
          ))}
        </ul>
      </details>
    </div>
  );
}

function EvalPanel({ data }) {
  if (!data) return null;
  const pct = (x) => `${Math.round(x * 100)}%`;
  const rows = data.curve.map((c) => ({
    threshold: c.threshold,
    Coverage: Math.round(c.coverage * 100),
    "Error on answered": Math.round(c.error_on_answered * 100),
  }));
  const cur = data.current;
  return (
    <div className="bg-white rounded-xl shadow p-5 space-y-3">
      <h3 className="font-semibold">Evaluation ({cur.cases} labeled claims)</h3>
      <div className="grid grid-cols-3 gap-2 text-center">
        {[["Accuracy", cur.accuracy], ["False 'Supported'", cur.false_supported_rate], ["Coverage", cur.coverage]].map(([k, v]) => (
          <div key={k} className="bg-gray-50 rounded p-2"><div className="text-xl font-bold">{pct(v)}</div><div className="text-xs text-gray-500">{k}</div></div>
        ))}
      </div>
      <p className="text-xs text-gray-500">Abstention curve: a higher match threshold means more "needs review" and fewer wrong answers.</p>
      <div className="h-56">
        <ResponsiveContainer>
          <LineChart data={rows}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis dataKey="threshold" /><YAxis unit="%" /><Tooltip /><Legend />
            <Line dataKey="Coverage" stroke="#2563eb" /><Line dataKey="Error on answered" stroke="#dc2626" />
          </LineChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}

export default function App() {
  const [form, setForm] = useState({ company: "", role: "" });
  const [results, setResults] = useState([]);
  const [history, setHistory] = useState([]);
  const [evalData, setEvalData] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const refresh = () => getHistory().then(setHistory).catch(() => {});
  useEffect(() => { refresh(); getEval().then(setEvalData).catch(() => {}); }, []);

  async function submit(e) {
    e.preventDefault();
    setLoading(true); setError("");
    try {
      const verdict = await verify(form);
      setResults((r) => [{ claim: form, verdict }, ...r]);
      refresh();
    } catch (err) { setError(err.message); }
    setLoading(false);
  }

  return (
    <div className="min-h-screen bg-gray-50 p-6">
      <div className="max-w-5xl mx-auto grid md:grid-cols-3 gap-6">
        <div className="md:col-span-2 space-y-4">
          <header>
            <h1 className="text-2xl font-bold">Hiring Claim Verifier</h1>
            <p className="text-gray-500 text-sm">Checks hiring claims against official sources. Refuses to guess.</p>
          </header>
          <form onSubmit={submit} className="bg-white rounded-xl shadow p-5 grid sm:grid-cols-3 gap-3">
            <input required placeholder="Company" value={form.company} onChange={(e) => setForm({ ...form, company: e.target.value })} className="border rounded px-3 py-2" />
            <input required placeholder="Role (e.g. SAP Consultant)" value={form.role} onChange={(e) => setForm({ ...form, role: e.target.value })} className="border rounded px-3 py-2" />
            <button disabled={loading} className="bg-blue-600 text-white rounded px-3 py-2 disabled:opacity-50">{loading ? "Checking..." : "Verify claim"}</button>
          </form>
          {error && <p className="text-red-600 text-sm">{error}</p>}
          {results.map((r, i) => <ResultCard key={i} {...r} />)}
        </div>
        <aside className="space-y-4">
          <EvalPanel data={evalData} />
          <div className="bg-white rounded-xl shadow p-5">
            <h3 className="font-semibold mb-2">History</h3>
            <ul className="space-y-2">
              {history.length === 0 && <li className="text-sm text-gray-400">No checks yet.</li>}
              {history.map((h) => (
                <li key={h.id} className="flex justify-between items-center text-sm">
                  <span>{h.company} · {h.role}</span><Badge status={h.status} />
                </li>
              ))}
            </ul>
          </div>
        </aside>
      </div>
    </div>
  );
}
