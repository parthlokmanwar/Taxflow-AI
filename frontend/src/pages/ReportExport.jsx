import { useState } from "react";
import ScreenShell from "../components/ScreenShell.jsx";
import { downloadReport } from "../services/api.js";

export default function ReportExport() {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState(false);

  const handleDownload = async () => {
    setLoading(true);
    setError("");
    setSuccess(false);
    try {
      await downloadReport();
      setSuccess(true);
    } catch (e) {
      setError("Failed to generate report. Make sure you have transactions uploaded.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <ScreenShell
      title="Report Export"
      subtitle="Download your FY 2025-26 tax summary as a PDF."
    >
      <div className="max-w-lg space-y-4">
        <div className="rounded-xl border border-gray-200 bg-white p-6 shadow-sm space-y-4">
          <h2 className="font-semibold text-gray-800">Tax Summary PDF</h2>
          <p className="text-sm text-gray-500">
            Your report includes: income summary, ITR-3 vs ITR-4 comparison, audit risk score,
            financial health score, and the first 20 transactions.
          </p>

          <div className="space-y-2 text-sm">
            <div className="flex items-center gap-2 text-gray-600">
              <span className="text-green-500">✓</span> Income & expense breakdown
            </div>
            <div className="flex items-center gap-2 text-gray-600">
              <span className="text-green-500">✓</span> ITR-3 vs ITR-4 tax comparison & recommendation
            </div>
            <div className="flex items-center gap-2 text-gray-600">
              <span className="text-green-500">✓</span> Audit risk assessment with flagged items
            </div>
            <div className="flex items-center gap-2 text-gray-600">
              <span className="text-green-500">✓</span> Financial health score
            </div>
            <div className="flex items-center gap-2 text-gray-600">
              <span className="text-green-500">✓</span> TDS credit summary
            </div>
          </div>

          <button
            onClick={handleDownload}
            disabled={loading}
            className="w-full rounded-lg bg-blue-600 px-4 py-3 text-sm font-medium text-white hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
          >
            {loading ? "Generating PDF..." : "Download Tax Report PDF"}
          </button>

          {success && (
            <div className="rounded-lg border border-green-200 bg-green-50 px-4 py-3 text-sm text-green-700">
              Report downloaded successfully.
            </div>
          )}
          {error && (
            <div className="rounded-lg border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-600">
              {error}
            </div>
          )}
        </div>

        <div className="rounded-xl border border-gray-200 bg-white p-6 shadow-sm space-y-3">
          <h2 className="font-semibold text-gray-800">Coming Soon</h2>
          <div className="space-y-2 text-sm text-gray-400">
            <div>JSON / CSV export for accountants</div>
            <div>ITR-ready schedule summary</div>
            <div>80C/80D proof document pack</div>
          </div>
        </div>
      </div>
    </ScreenShell>
  );
}
