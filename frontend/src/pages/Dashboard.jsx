import { useEffect, useMemo, useState } from "react";
import { Link } from "react-router-dom";
import ScreenShell from "../components/ScreenShell.jsx";
import Spinner from "../components/Spinner.jsx";
import { getTransactions, downloadReport, getHealthScore, deleteTransaction } from "../services/api.js";
import HealthGauge from "../components/HealthGauge.jsx";

const PAGE_SIZE = 20;
const FY_OPTIONS = ["FY2025-26", "FY2024-25", "FY2023-24", "FY2022-23"];

function Card({ label, value }) {
  return (
    <div className="bg-white rounded-xl border border-gray-200 shadow-sm p-5">
      <p className="text-sm text-gray-500 mb-1">{label}</p>
      <p className="text-2xl font-bold text-gray-900">{value}</p>
    </div>
  );
}

function formatINR(n) {
  return Number(n || 0).toLocaleString("en-IN");
}

export default function Dashboard() {
  const [data, setData] = useState(null);
  const [health, setHealth] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [selectedFY, setSelectedFY] = useState("FY2025-26");
  const [page, setPage] = useState(0);
  const [deletingId, setDeletingId] = useState(null);

  const fetchData = async (fy) => {
    setLoading(true);
    setError("");
    try {
      const [res, h] = await Promise.all([
        getTransactions({ financial_year: fy, limit: 500 }),
        getHealthScore(),
      ]);
      setData(res);
      setHealth(h);
      setPage(0);
    } catch (err) {
      setError("Failed to load data.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => { fetchData(selectedFY); }, [selectedFY]);

  const handleDownloadReport = async () => {
    try { await downloadReport(); } catch (_) { alert("Failed to download report"); }
  };

  const handleDelete = async (id) => {
    if (!window.confirm("Delete this transaction?")) return;
    setDeletingId(id);
    try {
      await deleteTransaction(id);
      setData(prev => ({ ...prev, items: prev.items.filter(t => t.id !== id) }));
    } catch (_) {
      alert("Failed to delete transaction.");
    } finally {
      setDeletingId(null);
    }
  };

  const kpis = useMemo(() => {
    if (!data?.items) return { totalIncome: 0, totalExpenses: 0, count: 0 };
    const items = data.items;
    const totalIncome = items.filter(t => t.direction === "in").reduce((s, t) => s + Math.abs(t.amount), 0);
    const totalExpenses = items.filter(t => t.direction === "out" && t.deductible).reduce((s, t) => s + Math.abs(t.amount), 0);
    return { totalIncome, totalExpenses, count: items.length };
  }, [data]);

  const allItems = data?.items || [];
  const totalPages = Math.ceil(allItems.length / PAGE_SIZE);
  const pageItems = allItems.slice(page * PAGE_SIZE, (page + 1) * PAGE_SIZE);

  return (
    <ScreenShell>
      <div className="flex items-center justify-between mb-1">
        <h1 className="text-2xl font-bold text-gray-900">Dashboard</h1>
        {/* FY selector */}
        <select
          value={selectedFY}
          onChange={e => setSelectedFY(e.target.value)}
          className="text-sm border border-gray-300 rounded-lg px-3 py-1.5 text-gray-700 focus:outline-none focus:ring-2 focus:ring-blue-500"
        >
          {FY_OPTIONS.map(fy => <option key={fy} value={fy}>{fy}</option>)}
        </select>
      </div>
      <p className="text-gray-500 mb-6">Your tax snapshot in ₹ for {selectedFY}.</p>

      <div className="bg-white rounded-xl border border-gray-200 shadow-sm p-5 mb-6">
        <div className="flex items-center justify-between mb-4">
          <p className="text-sm text-gray-500">Amounts shown in <span className="font-medium text-gray-800">₹ INR</span></p>
          <div className="flex gap-3">
            <Link to="/upload" className="rounded-lg border border-gray-300 bg-white px-4 py-2 text-sm text-gray-700 hover:border-gray-400 font-medium">
              Upload CSV
            </Link>
            <button onClick={handleDownloadReport}
              className="rounded-lg border border-green-600 bg-green-600 px-4 py-2 text-sm text-white hover:bg-green-700 font-medium">
              Download PDF
            </button>
          </div>
        </div>

        <HealthGauge data={health} />

        <div className="grid grid-cols-2 md:grid-cols-3 gap-4 mb-4">
          <Card label="Total Income" value={`₹ ${formatINR(kpis.totalIncome)}`} />
          <Card label="Deductible Expenses" value={`₹ ${formatINR(kpis.totalExpenses)}`} />
          <Card label="Transactions" value={kpis.count} />
        </div>

        {loading ? <Spinner label="Fetching transactions..." /> : null}
        {error ? <div className="mt-3 rounded-lg border border-red-200 bg-red-50 px-4 py-2 text-sm text-red-600">{error}</div> : null}

        {allItems.length > 0 && (
          <>
            <div className="rounded-xl border border-gray-200 overflow-hidden">
              <div className="bg-gray-50 px-4 py-3 border-b border-gray-200 flex items-center justify-between">
                <h2 className="font-semibold text-gray-800">
                  Transactions ({allItems.length})
                </h2>
                <span className="text-xs text-gray-500">
                  Page {page + 1} of {totalPages}
                </span>
              </div>
              <table className="w-full text-sm">
                <thead>
                  <tr className="bg-gray-50 border-b border-gray-200">
                    {["Date", "Narration", "Amount (₹)", "Category", "Deductible", "Section", ""].map(h => (
                      <th key={h} className="px-4 py-3 text-left text-xs font-semibold text-gray-600 uppercase tracking-wide">{h}</th>
                    ))}
                  </tr>
                </thead>
                <tbody>
                  {pageItems.map((t, i) => (
                    <tr key={t.id} className={i % 2 === 0 ? "bg-white" : "bg-gray-50"}>
                      <td className="px-4 py-3 text-gray-600 whitespace-nowrap">{t.date}</td>
                      <td className="px-4 py-3 text-gray-800 font-medium max-w-xs truncate">{t.narration}</td>
                      <td className={`px-4 py-3 font-semibold whitespace-nowrap ${t.direction === "out" ? "text-red-600" : "text-green-600"}`}>
                        {t.direction === "out" ? `-₹ ${formatINR(Math.abs(t.amount))}` : `₹ ${formatINR(t.amount)}`}
                      </td>
                      <td className="px-4 py-3 text-gray-600">{t.category}</td>
                      <td className={`px-4 py-3 font-medium ${t.deductible ? "text-green-600" : "text-red-500"}`}>
                        {t.deductible ? "Yes" : "No"}
                      </td>
                      <td className="px-4 py-3 text-gray-500">{t.section || "—"}</td>
                      <td className="px-4 py-3">
                        <button
                          onClick={() => handleDelete(t.id)}
                          disabled={deletingId === t.id}
                          className="text-xs text-red-500 hover:text-red-700 disabled:opacity-40"
                        >
                          {deletingId === t.id ? "..." : "Delete"}
                        </button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>

            {/* Pagination controls */}
            {totalPages > 1 && (
              <div className="flex items-center justify-between mt-3">
                <button
                  onClick={() => setPage(p => Math.max(0, p - 1))}
                  disabled={page === 0}
                  className="px-4 py-2 text-sm rounded-lg border border-gray-300 text-gray-700 hover:bg-gray-50 disabled:opacity-40 disabled:cursor-not-allowed"
                >
                  Previous
                </button>
                <div className="flex gap-1">
                  {Array.from({ length: Math.min(totalPages, 7) }, (_, i) => {
                    const p = totalPages <= 7 ? i : (page < 4 ? i : page - 3 + i);
                    if (p < 0 || p >= totalPages) return null;
                    return (
                      <button
                        key={p}
                        onClick={() => setPage(p)}
                        className={`w-8 h-8 text-xs rounded-lg ${p === page ? "bg-blue-600 text-white" : "border border-gray-300 text-gray-600 hover:bg-gray-50"}`}
                      >
                        {p + 1}
                      </button>
                    );
                  })}
                </div>
                <button
                  onClick={() => setPage(p => Math.min(totalPages - 1, p + 1))}
                  disabled={page >= totalPages - 1}
                  className="px-4 py-2 text-sm rounded-lg border border-gray-300 text-gray-700 hover:bg-gray-50 disabled:opacity-40 disabled:cursor-not-allowed"
                >
                  Next
                </button>
              </div>
            )}
          </>
        )}

        {!loading && allItems.length === 0 && (
          <div className="text-center py-12 text-gray-400">
            <p className="text-lg mb-2">No transactions for {selectedFY}</p>
            <Link to="/upload" className="text-blue-600 text-sm hover:underline">Upload a bank statement to get started</Link>
          </div>
        )}
      </div>
    </ScreenShell>
  );
}
