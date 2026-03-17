import { useState, useEffect } from 'react'
import { RefreshCw, Trash2, BarChart3, Database, MessageSquare, Star, Shield } from 'lucide-react'
import toast from 'react-hot-toast'
import Header from '../components/Header'
import { adminScrape, adminStats, adminQueries, adminKB, adminClearKB } from '../utils/api'

/* ── tiny stat card ─────────────────────────────────────────────────────── */
function StatCard({ label, value, icon, color }) {
  return (
    <div className="glass rounded-2xl p-4 flex items-center gap-4">
      <div className={`w-11 h-11 rounded-xl flex items-center justify-center ${color}`}>
        {icon}
      </div>
      <div>
        <p className="text-2xl font-display font-bold text-white">{value ?? '–'}</p>
        <p className="text-xs text-slate-400">{label}</p>
      </div>
    </div>
  )
}

/* ── tab pill ────────────────────────────────────────────────────────────── */
function Tab({ label, active, onClick, icon }) {
  return (
    <button
      onClick={onClick}
      className={`flex items-center gap-2 px-4 py-2 rounded-xl text-sm font-medium transition-all
                  ${active
                    ? 'bg-brand-600 text-white shadow-md'
                    : 'text-slate-400 hover:text-white hover:bg-brand-900/50'}`}
    >
      {icon}{label}
    </button>
  )
}

/* ════════════════════════════════════════════════════════════════════════════ */
export default function AdminPage() {
  const [adminKey, setAdminKey] = useState(
    () => localStorage.getItem('nist_admin_key') || ''
  )
  const [authed,   setAuthed]   = useState(false)
  const [tab,      setTab]      = useState('overview')
  const [stats,    setStats]    = useState(null)
  const [queries,  setQueries]  = useState([])
  const [kbDocs,   setKbDocs]   = useState([])
  const [busy,     setBusy]     = useState(false)

  /* ── auth ─────────────────────────────────────────────────────────────── */
  const handleAuth = async () => {
    try {
      await adminStats(adminKey)
      localStorage.setItem('nist_admin_key', adminKey)
      setAuthed(true)
      loadAll()
      toast.success('Authenticated ✓')
    } catch {
      toast.error('Invalid admin key')
    }
  }

  /* ── loaders ──────────────────────────────────────────────────────────── */
  const loadAll = async () => {
    await Promise.allSettled([loadStats(), loadQueries(), loadKB()])
  }

  const loadStats = async () => {
    const { data } = await adminStats(adminKey)
    setStats(data)
  }

  const loadQueries = async () => {
    const { data } = await adminQueries(adminKey, 50)
    setQueries(data.queries || [])
  }

  const loadKB = async () => {
    const { data } = await adminKB(adminKey)
    setKbDocs(data.documents || [])
  }

  /* ── actions ─────────────────────────────────────────────────────────── */
  const handleScrape = async (force = false) => {
    setBusy(true)
    try {
      const { data } = await adminScrape(adminKey, force)
      toast.success(data.message)
      await loadAll()
    } catch (e) {
      toast.error(e.response?.data?.detail || 'Scrape failed')
    } finally {
      setBusy(false)
    }
  }

  const handleClearKB = async () => {
    if (!confirm('Delete ALL indexed documents? This cannot be undone.')) return
    setBusy(true)
    try {
      await adminClearKB(adminKey)
      toast.success('Knowledge base cleared')
      await loadAll()
    } catch {
      toast.error('Failed to clear KB')
    } finally {
      setBusy(false)
    }
  }

  /* ── login screen ─────────────────────────────────────────────────────── */
  if (!authed) {
    return (
      <div className="flex flex-col h-screen relative z-10">
        <Header />
        <div className="flex-1 flex items-center justify-center">
          <div className="glass rounded-3xl p-8 w-full max-w-sm mx-4">
            <div className="flex items-center gap-3 mb-6">
              <div className="w-10 h-10 rounded-xl bg-brand-600 flex items-center justify-center">
                <Shield size={20} className="text-white" />
              </div>
              <div>
                <h2 className="font-display font-bold text-white text-lg">Admin Access</h2>
                <p className="text-xs text-slate-400">Enter your admin key to continue</p>
              </div>
            </div>
            <input
              type="password"
              value={adminKey}
              onChange={(e) => setAdminKey(e.target.value)}
              onKeyDown={(e) => e.key === 'Enter' && handleAuth()}
              placeholder="Admin secret key…"
              className="w-full px-4 py-3 rounded-xl bg-brand-950/70 border border-brand-800/50
                         text-slate-200 placeholder-slate-600 focus:outline-none
                         focus:border-brand-600 mb-4 text-sm"
            />
            <button
              onClick={handleAuth}
              className="w-full py-3 rounded-xl bg-brand-600 hover:bg-brand-500
                         text-white font-medium text-sm transition-colors"
            >
              Unlock Panel
            </button>
            <p className="text-center text-xs text-slate-600 mt-3">
              Default key: <code className="font-mono text-brand-400">change_me</code>
            </p>
          </div>
        </div>
      </div>
    )
  }

  /* ── main panel ───────────────────────────────────────────────────────── */
  return (
    <div className="flex flex-col h-screen overflow-hidden relative z-10">
      <Header />

      <div className="flex-1 overflow-y-auto px-4 py-6">
        <div className="max-w-5xl mx-auto">

          {/* Page header */}
          <div className="flex items-center justify-between mb-6">
            <h1 className="font-display font-bold text-2xl text-white">
              Admin Panel
            </h1>
            <button
              onClick={loadAll}
              className="flex items-center gap-2 text-sm text-slate-400 hover:text-white
                         px-3 py-2 rounded-xl hover:bg-brand-900/50 transition-colors"
            >
              <RefreshCw size={14} /> Refresh
            </button>
          </div>

          {/* Tabs */}
          <div className="flex gap-2 mb-6 flex-wrap">
            <Tab label="Overview"  active={tab==='overview'}  onClick={()=>setTab('overview')}  icon={<BarChart3 size={14}/>} />
            <Tab label="Knowledge Base" active={tab==='kb'}   onClick={()=>setTab('kb')}        icon={<Database  size={14}/>} />
            <Tab label="Query Logs"     active={tab==='logs'} onClick={()=>setTab('logs')}      icon={<MessageSquare size={14}/>} />
          </div>

          {/* ── Overview tab ────────────────────────────────────────────── */}
          {tab === 'overview' && (
            <div className="space-y-6 animate-fade-in">
              {/* Stats grid */}
              <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                <StatCard label="Indexed Chunks"  value={stats?.total_documents}  icon={<Database size={20} className="text-brand-300"/>} color="bg-brand-900/60" />
                <StatCard label="Total Queries"   value={stats?.total_queries}    icon={<MessageSquare size={20} className="text-green-400"/>} color="bg-green-900/30" />
                <StatCard label="Feedback Entries" value={stats?.total_feedback}  icon={<Star size={20} className="text-accent-400"/>} color="bg-accent-900/30" />
                <StatCard label="Avg Rating"      value={stats?.average_rating ? `${stats.average_rating}/5` : '–'} icon={<BarChart3 size={20} className="text-purple-400"/>} color="bg-purple-900/30" />
              </div>

              {/* Language breakdown */}
              {stats?.languages_used && Object.keys(stats.languages_used).length > 0 && (
                <div className="glass rounded-2xl p-5">
                  <h3 className="font-display font-semibold text-white mb-4">Languages Used</h3>
                  <div className="flex flex-wrap gap-3">
                    {Object.entries(stats.languages_used).sort((a,b)=>b[1]-a[1]).map(([lang, count]) => (
                      <div key={lang} className="flex items-center gap-2 px-3 py-2 rounded-xl bg-brand-950/60 border border-brand-800/40">
                        <span className="text-sm font-mono text-brand-300 uppercase">{lang}</span>
                        <span className="text-xs text-slate-400">{count} queries</span>
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {/* Scrape actions */}
              <div className="glass rounded-2xl p-5">
                <h3 className="font-display font-semibold text-white mb-2">Knowledge Base Management</h3>
                <p className="text-sm text-slate-400 mb-4">
                  Scrape the NIST website and index content into the vector database.
                  Use "Force Refresh" to delete existing data and re-index from scratch.
                </p>
                <div className="flex flex-wrap gap-3">
                  <button
                    onClick={() => handleScrape(false)}
                    disabled={busy}
                    className="flex items-center gap-2 px-4 py-2 rounded-xl bg-brand-600 hover:bg-brand-500
                               text-white text-sm font-medium transition-colors disabled:opacity-50"
                  >
                    <RefreshCw size={15} className={busy ? 'animate-spin' : ''} />
                    Scrape & Index
                  </button>
                  <button
                    onClick={() => handleScrape(true)}
                    disabled={busy}
                    className="flex items-center gap-2 px-4 py-2 rounded-xl bg-orange-700/50 hover:bg-orange-700
                               border border-orange-600/40 text-orange-300 text-sm font-medium transition-colors disabled:opacity-50"
                  >
                    Force Refresh
                  </button>
                  <button
                    onClick={handleClearKB}
                    disabled={busy}
                    className="flex items-center gap-2 px-4 py-2 rounded-xl bg-red-900/40 hover:bg-red-900/70
                               border border-red-700/40 text-red-400 text-sm font-medium transition-colors disabled:opacity-50"
                  >
                    <Trash2 size={15} /> Clear KB
                  </button>
                </div>
              </div>
            </div>
          )}

          {/* ── KB tab ──────────────────────────────────────────────────── */}
          {tab === 'kb' && (
            <div className="animate-fade-in">
              <p className="text-sm text-slate-400 mb-4">
                {kbDocs.length} document chunks indexed
              </p>
              <div className="space-y-3">
                {kbDocs.length === 0 && (
                  <div className="glass rounded-2xl p-8 text-center text-slate-500">
                    No documents indexed yet. Go to Overview → Scrape & Index.
                  </div>
                )}
                {kbDocs.map((doc) => (
                  <div key={doc.id} className="glass rounded-2xl p-4 hover:border-brand-700/50 transition-colors">
                    <div className="flex items-start justify-between gap-3">
                      <div className="flex-1 min-w-0">
                        <p className="text-sm font-medium text-brand-300 truncate">{doc.title}</p>
                        <p className="text-xs text-slate-500 mb-2 truncate">{doc.url}</p>
                        <p className="text-xs text-slate-400 leading-relaxed line-clamp-2">
                          {doc.content_preview}
                        </p>
                      </div>
                      <span className="text-xs text-slate-600 shrink-0 font-mono">
                        {doc.id.slice(0, 8)}
                      </span>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* ── Logs tab ────────────────────────────────────────────────── */}
          {tab === 'logs' && (
            <div className="animate-fade-in">
              <p className="text-sm text-slate-400 mb-4">{queries.length} recent queries</p>
              <div className="space-y-3">
                {queries.length === 0 && (
                  <div className="glass rounded-2xl p-8 text-center text-slate-500">
                    No queries logged yet.
                  </div>
                )}
                {[...queries].reverse().map((q, i) => (
                  <div key={i} className="glass rounded-2xl p-4">
                    <div className="flex items-center justify-between mb-2">
                      <span className="text-xs font-mono text-brand-400 uppercase">{q.detected_language}</span>
                      <span className="text-xs text-slate-500">
                        {new Date(q.timestamp).toLocaleString()}
                      </span>
                    </div>
                    <p className="text-sm text-slate-300 mb-1">
                      <span className="text-slate-500">Q: </span>{q.raw_query}
                    </p>
                    <p className="text-xs text-slate-500 line-clamp-2">
                      <span>A: </span>{q.answer_preview}
                    </p>
                  </div>
                ))}
              </div>
            </div>
          )}

        </div>
      </div>
    </div>
  )
}
