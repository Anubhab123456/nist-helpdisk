import { Link, useLocation } from 'react-router-dom'
import { GraduationCap, LayoutDashboard, MessageSquare } from 'lucide-react'

export default function Header() {
  const { pathname } = useLocation()

  return (
    <header className="relative z-10 flex items-center justify-between px-6 py-4 border-b border-brand-900/40 glass">
      {/* Logo */}
      <Link to="/" className="flex items-center gap-3 group">
        <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-brand-500 to-accent-500
                        flex items-center justify-center shadow-lg
                        group-hover:scale-105 transition-transform">
          <GraduationCap size={22} className="text-white" />
        </div>
        <div className="leading-tight">
          <div className="font-display font-bold text-lg text-white tracking-tight">
            NIST <span className="text-gradient">Helpdesk</span>
          </div>
          <div className="text-xs text-slate-400 font-body">
            AI-Powered University Assistant
          </div>
        </div>
      </Link>

      {/* Nav */}
      <nav className="flex items-center gap-2">
        <NavLink to="/" active={pathname === '/'} icon={<MessageSquare size={16} />}>
          Chat
        </NavLink>
        <NavLink to="/admin" active={pathname === '/admin'} icon={<LayoutDashboard size={16} />}>
          Admin
        </NavLink>
      </nav>
    </header>
  )
}

function NavLink({ to, active, icon, children }) {
  return (
    <Link
      to={to}
      className={`flex items-center gap-1.5 px-4 py-2 rounded-lg text-sm font-medium
                  transition-all duration-200
                  ${active
                    ? 'bg-brand-600 text-white shadow-lg shadow-brand-900/50'
                    : 'text-slate-400 hover:text-white hover:bg-brand-900/50'}`}
    >
      {icon}
      {children}
    </Link>
  )
}
