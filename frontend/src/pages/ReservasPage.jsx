import { useState, useEffect, useRef } from 'react'
import api from '../api'

function authHeader() {
  return { Authorization: `Bearer ${localStorage.getItem('token')}` }
}

// Dropdown com busca que exibe 5 itens por vez
function SearchSelect({ label, items, value, onChange, placeholder, displayKey = 'nome', required }) {
  const [query, setQuery] = useState('')
  const [open, setOpen] = useState(false)
  const ref = useRef(null)

  const selected = items.find(i => String(i.id) === String(value))
  const normalize = s => s.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase()
  const filtered = items
    .filter(i => normalize(i[displayKey]).includes(normalize(query)))

  useEffect(() => {
    function handleClick(e) {
      if (ref.current && !ref.current.contains(e.target)) setOpen(false)
    }
    document.addEventListener('mousedown', handleClick)
    return () => document.removeEventListener('mousedown', handleClick)
  }, [])

  function select(item) {
    onChange(item.id)
    setQuery('')
    setOpen(false)
  }

  function clear() {
    onChange('')
    setQuery('')
  }

  return (
    <div className="field" ref={ref} style={{ position: 'relative' }}>
      <label>{label}</label>
      <div
        style={{
          background: 'var(--surface3)', border: `1px solid ${open ? 'var(--accent)' : 'var(--border)'}`,
          borderRadius: 10, padding: '10px 14px', cursor: 'pointer',
          display: 'flex', alignItems: 'center', justifyContent: 'space-between',
          transition: 'border-color .2s',
        }}
        onClick={() => { setOpen(o => !o); setQuery('') }}
      >
        <span style={{ color: selected ? 'var(--text)' : 'var(--text-muted)', fontSize: 14, overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
          {selected ? selected[displayKey] : placeholder}
        </span>
        <span style={{ display: 'flex', gap: 6, flexShrink: 0 }}>
          {selected && (
            <span
              style={{ color: 'var(--text-muted)', fontSize: 12, padding: '0 4px' }}
              onClick={e => { e.stopPropagation(); clear() }}
            >✕</span>
          )}
          <span style={{ color: 'var(--text-muted)', fontSize: 11 }}>{open ? '▲' : '▼'}</span>
        </span>
      </div>

      {open && (
        <div style={{
          position: 'absolute', top: 'calc(100% + 4px)', left: 0, right: 0, zIndex: 100,
          background: 'var(--surface2)', border: '1px solid var(--border)',
          borderRadius: 10, overflow: 'hidden', boxShadow: '0 8px 24px rgba(0,0,0,.4)',
        }}>
          <div style={{ padding: '8px 10px', borderBottom: '1px solid var(--border)' }}>
            <input
              autoFocus
              placeholder="Buscar…"
              value={query}
              onChange={e => setQuery(e.target.value)}
              onClick={e => e.stopPropagation()}
              style={{ background: 'var(--surface3)', border: '1px solid var(--border)', borderRadius: 6, padding: '6px 10px', fontSize: 13, width: '100%' }}
            />
          </div>
          <div style={{ maxHeight: 200, overflowY: 'auto' }}>
            {filtered.length === 0 ? (
              <div style={{ padding: '12px 14px', color: 'var(--text-muted)', fontSize: 13 }}>Nenhum resultado</div>
            ) : filtered.map(item => (
              <div
                key={item.id}
                onClick={() => select(item)}
                style={{
                  padding: '10px 14px', fontSize: 14, cursor: 'pointer',
                  borderBottom: '1px solid var(--border)',
                  background: String(item.id) === String(value) ? 'var(--surface3)' : 'transparent',
                  color: String(item.id) === String(value) ? 'var(--accent)' : 'var(--text)',
                  transition: 'background .1s',
                }}
                onMouseEnter={e => e.currentTarget.style.background = 'var(--surface3)'}
                onMouseLeave={e => e.currentTarget.style.background = String(item.id) === String(value) ? 'var(--surface3)' : 'transparent'}
              >
                {item[displayKey]}
              </div>
            ))}
          </div>
          {filtered.length === 0 && (
            <div style={{ padding: '12px 14px', color: 'var(--text-muted)', fontSize: 13 }}>Nenhum resultado</div>
          )} </div>
      )}
      {required && <input type="text" value={value} required onChange={() => {}} style={{ position: 'absolute', opacity: 0, height: 0, width: 0, pointerEvents: 'none' }} />}
    </div>
  )
}

function badge(dataDevStr) {
  const hoje = new Date()
  const dev = new Date(dataDevStr)
  const diff = Math.ceil((dev - hoje) / 86400000)
  if (diff < 0) return { label: `${Math.abs(diff)}d vencido`, color: 'var(--red)' }
  if (diff <= 3) return { label: `${diff}d restantes`, color: '#e09050' }
  return { label: `${diff}d restantes`, color: 'var(--green)' }
}

export default function ReservasPage() {
  const [reservas, setReservas] = useState([])
  const [livros, setLivros] = useState([])
  const [clientes, setClientes] = useState([])
  const [livroId, setLivroId] = useState('')
  const [clienteId, setClienteId] = useState('')
  const [dataReserva, setDataReserva] = useState('')
  const [dataDevolucao, setDataDevolucao] = useState('')
  const [erro, setErro] = useState('')
  const [sucesso, setSucesso] = useState('')
  const [loading, setLoading] = useState(false)

  async function fetchAll() {
    try {
      const [r, l, c] = await Promise.all([
        api.get('/reservas', { headers: authHeader() }),
        api.get('/livros', { headers: authHeader() }),
        api.get('/clientes', { headers: authHeader() }),
      ])
      setReservas(r.data)
      setLivros(l.data)
      setClientes(c.data)
    } catch {}
  }

  useEffect(() => { fetchAll() }, [])

  async function handleSubmit(e) {
    e.preventDefault()
    setErro(''); setSucesso(''); setLoading(true)
    try {
      await api.post('/reservas', {
        livro_id: parseInt(livroId),
        cliente_id: parseInt(clienteId),
        data_reserva: dataReserva,
        data_devolucao: dataDevolucao,
      }, { headers: authHeader() })
      setSucesso('Reserva criada com sucesso!')
      setLivroId(''); setClienteId(''); setDataReserva(''); setDataDevolucao('')
      fetchAll()
    } catch (error) {
      setErro(error.response?.data?.detail || 'Erro ao criar reserva')
    } finally { setLoading(false) }
  }

  return (
    <div style={{ display: 'grid', gridTemplateColumns: '1fr 340px', gap: 24, alignItems: 'start' }}>

      {/* Lista */}
      <div style={{ minWidth: 0 }}>
        <div style={{ marginBottom: 20 }}>
          <h1 style={{ fontSize: 24, marginBottom: 4 }}>Reservas & Empréstimos</h1>
          <p style={{ color: 'var(--text-muted)', fontSize: 13 }}>{reservas.length} reservas ativas</p>
        </div>

        <div className="card" style={{ padding: 0, overflowX: 'auto', overflowY: 'auto', maxHeight: 'calc(100vh - 180px)' }}>
          <table style={{ width: '100%', borderCollapse: 'collapse' }}>
            <thead style={{ position: 'sticky', top: 0, background: 'var(--surface1)', zIndex: 1 }}>
              <tr style={{ borderBottom: '1px solid var(--border)' }}>
                {['Livro', 'Cliente', 'Responsável', 'Reserva', 'Devolução', 'Status'].map(h => (
                  <th key={h} style={{
                    padding: '12px 16px', textAlign: 'left',
                    fontSize: 11, fontWeight: 600, letterSpacing: '.06em',
                    textTransform: 'uppercase', color: 'var(--text-muted)',
                  }}>{h}</th>
                ))}
              </tr>
            </thead>
            <tbody>
              {reservas.length === 0 ? (
                <tr><td colSpan={6} style={{ padding: 40, textAlign: 'center', color: 'var(--text-muted)' }}>
                  Nenhuma reserva cadastrada ainda.
                </td></tr>
              ) : [...reservas].sort((a, b) => new Date(b.data_reserva) - new Date(a.data_reserva)).map((r, i, arr) => {
                const { label, color } = badge(r.data_devolucao)
                return (
                  <tr key={r.id}
                    style={{ borderBottom: i < arr.length - 1 ? '1px solid var(--border)' : 'none' }}
                    onMouseEnter={e => e.currentTarget.style.background = 'var(--surface2)'}
                    onMouseLeave={e => e.currentTarget.style.background = 'transparent'}
                  >
                    <td style={{ padding: '12px 16px', fontWeight: 500, maxWidth: 160 }}>
                      <div style={{ overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
                        {r.titulo_livro}
                      </div>
                    </td>
                    <td style={{ padding: '12px 16px', color: 'var(--text-muted)', fontSize: 13 }}>{r.nome_cliente}</td>
                    <td style={{ padding: '12px 16px', color: 'var(--text-muted)', fontSize: 13 }}>{r.nome_usuario}</td>
                    <td style={{ padding: '12px 16px', fontSize: 12, color: 'var(--text-muted)' }}>
                      {new Date(r.data_reserva + 'T12:00:00').toLocaleDateString('pt-BR')}
                    </td>
                    <td style={{ padding: '12px 16px', fontSize: 12, color: 'var(--text-muted)' }}>
                      {new Date(r.data_devolucao + 'T12:00:00').toLocaleDateString('pt-BR')}
                    </td>
                    <td style={{ padding: '12px 16px' }}>
                      <span style={{
                        background: color + '22', color, border: `1px solid ${color}44`,
                        borderRadius: 6, padding: '2px 8px', fontSize: 11, fontWeight: 600,
                      }}>{label}</span>
                    </td>
                  </tr>
                )
              })}
            </tbody>
          </table>
        </div>
      </div>

      {/* Formulário */}
      <div className="card" style={{ position: 'sticky', top: 0 }}>
        <h3 style={{ fontSize: 16, marginBottom: 20 }}>🔖 Nova reserva</h3>
        <form onSubmit={handleSubmit}>
          <SearchSelect
            label="Livro"
            items={[...livros].sort((a, b) => a.titulo.localeCompare(b.titulo, 'pt-BR'))}
            value={livroId}
            onChange={setLivroId}
            placeholder="Selecione um livro…"
            displayKey="titulo"
            required
          />
          <SearchSelect
            label="Cliente"
            items={[...clientes].sort((a, b) => a.nome.localeCompare(b.nome, 'pt-BR'))}
            value={clienteId}
            onChange={setClienteId}
            placeholder="Selecione um cliente…"
            displayKey="nome"
            required
          />
          <div className="field">
            <label>Data de reserva</label>
            <input type="date" value={dataReserva} onChange={e => setDataReserva(e.target.value)} required />
          </div>
          <div className="field">
            <label>Data de devolução</label>
            <input type="date" value={dataDevolucao} onChange={e => setDataDevolucao(e.target.value)} required />
          </div>
          {erro && <p className="msg-error">{erro}</p>}
          {sucesso && <p className="msg-success">{sucesso}</p>}
          <button type="submit" className="btn-primary" style={{ width: '100%', marginTop: 4 }} disabled={loading}>
            {loading ? 'Salvando…' : 'Criar reserva'}
          </button>
        </form>
      </div>
    </div>
  )
}
