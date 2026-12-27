import React, { useState, useEffect } from 'react';
import { Sparkles, BookOpen, MessageSquare, Table, BrainCircuit, FileText } from 'lucide-react';

export default function App() {
  const [activeTab, setActiveTab] = useState<'papers' | 'companion' | 'review' | 'gaps' | 'assistant'>('papers');
  const [systemStatus, setSystemStatus] = useState<any>(null);

  useEffect(() => {
    fetch('/api/system/status')
      .then(r => r.json())
      .then(d => setSystemStatus(d))
      .catch(e => console.error("API error", e));
  }, []);

  return (
    <div className="min-h-screen bg-slate-50 flex flex-col text-slate-900">
      <header className="bg-white border-b border-slate-200 px-6 py-4 flex justify-between items-center shadow-sm">
        <div className="flex items-center space-x-3">
          <div className="w-10 h-10 rounded-xl bg-indigo-600 flex items-center justify-center text-white">
            <Sparkles className="w-5 h-5" />
          </div>
          <div>
            <h1 className="text-xl font-bold tracking-tight">LUMORA</h1>
            <p className="text-xs text-slate-500">LLM-Based Research Assistant & Gap Finder</p>
          </div>
        </div>
        <div className="flex items-center space-x-2 text-xs">
          <span className="px-2.5 py-1 rounded-full bg-emerald-50 text-emerald-700 font-semibold border border-emerald-200">
            ● DB: {systemStatus?.database?.type || 'Connected'}
          </span>
          <span className="px-2.5 py-1 rounded-full bg-indigo-50 text-indigo-700 font-semibold border border-indigo-200">
            {systemStatus?.llm_engine?.active_provider || 'Academic RAG Engine'}
          </span>
        </div>
      </header>

      <div className="max-w-7xl mx-auto w-full p-6 space-y-6 flex-1">
        <div className="border-b border-slate-200 flex space-x-8">
          <button onClick={() => setActiveTab('papers')} className={`pb-3 font-semibold text-sm flex items-center space-x-2 ${activeTab === 'papers' ? 'border-b-2 border-indigo-600 text-indigo-600' : 'text-slate-500'}`}>
            <BookOpen className="w-4 h-4" /> <span>1. Paper Ingestion</span>
          </button>
          <button onClick={() => setActiveTab('companion')} className={`pb-3 font-semibold text-sm flex items-center space-x-2 ${activeTab === 'companion' ? 'border-b-2 border-indigo-600 text-indigo-600' : 'text-slate-500'}`}>
            <MessageSquare className="w-4 h-4" /> <span>2. AI Companion</span>
          </button>
          <button onClick={() => setActiveTab('review')} className={`pb-3 font-semibold text-sm flex items-center space-x-2 ${activeTab === 'review' ? 'border-b-2 border-indigo-600 text-indigo-600' : 'text-slate-500'}`}>
            <Table className="w-4 h-4" /> <span>3. Literature Review</span>
          </button>
          <button onClick={() => setActiveTab('gaps')} className={`pb-3 font-semibold text-sm flex items-center space-x-2 ${activeTab === 'gaps' ? 'border-b-2 border-indigo-600 text-indigo-600' : 'text-slate-500'}`}>
            <BrainCircuit className="w-4 h-4" /> <span>4. Explainable Gaps (XAI)</span>
          </button>
          <button onClick={() => setActiveTab('assistant')} className={`pb-3 font-semibold text-sm flex items-center space-x-2 ${activeTab === 'assistant' ? 'border-b-2 border-indigo-600 text-indigo-600' : 'text-slate-500'}`}>
            <FileText className="w-4 h-4" /> <span>5. Paper Assistant</span>
          </button>
        </div>

        <div className="bg-white p-6 rounded-2xl border border-slate-200 shadow-sm">
          <p className="text-sm text-slate-600">
            LUMORA fullstack system is running. You can interact directly with all 4 sub-project modules via the built-in UI or this React frontend.
          </p>
        </div>
      </div>
    </div>
  );
}
