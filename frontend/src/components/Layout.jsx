import { Link, Outlet, useNavigate, useLocation } from 'react-router-dom'

const NAV = [
  { to: '/livros',   icon: '📚', label: 'Acervo' },
  { to: '/reservas', icon: '🔖', label: 'Reservas' },
  { to: '/clientes', icon: '👥', label: 'Clientes' },
]

export default function Layout() {
  const navigate = useNavigate()
  const { pathname } = useLocation()

  function handleLogout() {
    localStorage.removeItem('token')
    navigate('/login')
  }

  return (
    <div style={{ display: 'flex', minHeight: '100vh' }}>
      {/* Sidebar */}
      <aside style={{
        width: 220, flexShrink: 0,
        background: 'var(--surface1)',
        borderRight: '1px solid var(--border)',
        display: 'flex', flexDirection: 'column',
        padding: '28px 0',
      }}>
        <div style={{ padding: '0 24px 28px', borderBottom: '1px solid var(--border)' }}>
          <div style={{ fontFamily: 'Playfair Display, serif', fontSize: 20, fontWeight: 700, color: 'var(--accent)' }}>
            📖 Biblioteca
          </div>
          <div style={{ fontSize: 11, color: 'var(--text-muted)', marginTop: 4 }}>Sistema de Acervo</div>
        </div>

        <nav style={{ flex: 1, padding: '20px 12px' }}>
          {NAV.map(({ to, icon, label }) => {
            const active = pathname.startsWith(to)
            return (
              <Link key={to} to={to} style={{
                display: 'flex', alignItems: 'center', gap: 10,
                padding: '10px 12px', borderRadius: 8, marginBottom: 4,
                background: active ? 'var(--surface3)' : 'transparent',
                color: active ? 'var(--accent)' : 'var(--text-muted)',
                fontWeight: active ? 600 : 400,
                fontSize: 14,
                borderLeft: active ? '2px solid var(--accent)' : '2px solid transparent',
                transition: 'all .15s',
              }}>
                <span>{icon}</span> {label}
              </Link>
            )
          })}
        </nav>

        <div style={{ padding: '16px 24px', borderTop: '1px solid var(--border)' }}>
          <button className="btn-ghost" style={{ width: '100%', fontSize: 13 }} onClick={handleLogout}>
            ↩ Sair
          </button>
        </div>
      </aside>

      {/* Main */}
      <div style={{ flex: 1, display: 'flex', flexDirection: 'column', overflow: 'auto' }}>
        <header style={{
          background: 'var(--surface1)',
          borderBottom: '1px solid var(--border)',
          padding: '16px 32px',
          display: 'flex', alignItems: 'center', justifyContent: 'space-between',
        }}>
          <h2 style={{ fontSize: 18, fontWeight: 600 }}>
            {NAV.find(n => pathname.startsWith(n.to))?.label ?? 'Biblioteca'}
          </h2>
          <span style={{ fontSize: 12, color: 'var(--text-muted)' }}>
            {new Date().toLocaleDateString('pt-BR', { weekday: 'long', day: 'numeric', month: 'long' })}
          </span>
        </header>

        <main style={{ flex: 1, padding: '32px' }}>
          <Outlet />
        </main>
      </div>
    </div>
  )
}
