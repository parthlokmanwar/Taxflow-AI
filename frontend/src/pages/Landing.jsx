import { Link } from "react-router-dom";

export default function Landing() {
  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-900 to-slate-800 flex flex-col">
      <div className="max-w-4xl mx-auto px-6 py-16 flex-1 flex flex-col justify-center">
        <div className="mb-3 text-blue-400 font-semibold text-sm tracking-widest uppercase">TaxFlow AI</div>
        <h1 className="text-4xl md:text-5xl font-bold text-white mb-4 leading-tight">
          AI-powered tax optimization<br/>for Indian professionals
        </h1>
        <p className="text-slate-300 text-lg mb-8 max-w-xl">
          Upload bank statements, track 80C deductions, reconcile TDS, and get an ITR recommendation — all in one place.
        </p>

        <div className="flex gap-4 mb-12">
          <Link to="/register"
            className="rounded-xl bg-blue-600 hover:bg-blue-700 px-6 py-3 text-sm font-semibold text-white transition-colors">
            Get started free
          </Link>
          <Link to="/login"
            className="rounded-xl border border-slate-600 hover:border-slate-400 px-6 py-3 text-sm font-medium text-slate-200 transition-colors">
            Sign in
          </Link>
        </div>

        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          {[
            { label: "8 Banks", desc: "HDFC, SBI, ICICI, Axis…" },
            { label: "Auto OCR", desc: "Receipt data extraction" },
            { label: "ITR-3 vs 4", desc: "Optimal form picker" },
            { label: "AI Chat", desc: "Personal tax advisor" },
          ].map(f => (
            <div key={f.label} className="rounded-2xl border border-slate-700 bg-slate-800/50 p-4">
              <div className="font-semibold text-white text-sm mb-1">{f.label}</div>
              <div className="text-slate-400 text-xs">{f.desc}</div>
            </div>
          ))}
        </div>
      </div>
      <div className="text-center text-slate-500 text-xs py-4">
        FY 2025-26 · New Tax Regime · Section 87A rebate up to ₹12L
      </div>
    </div>
  );
}
