import { useState, useEffect } from 'react'
import api from '../api'

function authHeader() {
  return { Authorization: `Bearer ${localStorage.getItem('token')}` }
}

export default function LivrosPage() {
  const [livros, setLivros] = useState([])
  const [titulo, setTitulo] = useState('')
  const [autor, setAutor] = useState('')
  const [corredor, setCorredor] = useState('')
  const [erro, setErro] = useState('')
  const [sucesso, setSucesso] = useState('')
  const [loading, setLoading] = useState(false)
  const [busca, setBusca] = useState('')

  async function fetchLivros() {
    try {
      const { data } = await api.get('/livros', { headers: authHeader() })
      setLivros(data)
    } catch {}
  }

  useEffect(() => { fetchLivros() }, [])

  async function handleSubmit(e) {
    e.preventDefault()
    setErro(''); setSucesso(''); setLoading(true)
    try {
      await api.post('/livros', { titulo, autor, corredor }, { headers: authHeader() })
      setSucesso('Livro cadastrado com sucesso!')
      setTitulo(''); setAutor(''); setCorredor('')
      fetchLivros()
    } catch (error) {
      setErro(error.response?.data?.detail || 'Erro ao cadastrar livro')
    } finally { setLoading(false) }
  }

  const filtrados = livros.filter(l =>
    l.titulo.toLowerCase().includes(busca.toLowerCase()) ||
    l.autor.toLowerCase().includes(busca.toLowerCase()) ||
    l.corredor.toLowerCase().includes(busca.toLowerCase())
  ).sort((a, b) => a.titulo.localeCompare(b.titulo, 'pt-BR'))

  return (
    <div style={{ display: 'grid', gridTemplateColumns: '1fr 320px', gap: 24, alignItems: 'start' }}>

      {/* Lista */}
      <div>
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: 20 }}>
          <div>
            <h1 style={{ fontSize: 24, marginBottom: 4 }}>Acervo</h1>
            <p style={{ color: 'var(--text-muted)', fontSize: 13 }}>{livros.length} títulos cadastrados</p>
          </div>
          <input
            style={{ width: 220 }}
            placeholder="🔍  Buscar título, autor…"
            value={busca}
            onChange={e => setBusca(e.target.value)}
          />
        </div>

        <div className="card" style={{ padding: 0, overflow: 'auto', maxHeight: '70vh' }}>
          <table style={{ width: '100%', borderCollapse: 'collapse' }}>
            <thead style={{ position: 'sticky', top: 0, background: 'var(--surface1)', zIndex: 1 }}>
              <tr style={{ borderBottom: '1px solid var(--border)' }}>
                {['Título', 'Autor', 'Corredor'].map(h => (
                  <th key={h} style={{
                    padding: '12px 20px', textAlign: 'left',
                    fontSize: 11, fontWeight: 600, letterSpacing: '.06em',
                    textTransform: 'uppercase', color: 'var(--text-muted)',
                  }}>{h}</th>
                ))}
              </tr>
            </thead>
            <tbody>
              {filtrados.length === 0 ? (
                <tr><td colSpan={3} style={{ padding: 40, textAlign: 'center', color: 'var(--text-muted)' }}>
                  {busca ? 'Nenhum resultado encontrado.' : 'Nenhum livro cadastrado ainda.'}
                </td></tr>
              ) : filtrados.map((livro, i) => (
                <tr key={livro.id} style={{
                  borderBottom: i < filtrados.length - 1 ? '1px solid var(--border)' : 'none',
                  transition: 'background .15s',
                }}
                  onMouseEnter={e => e.currentTarget.style.background = 'var(--surface2)'}
                  onMouseLeave={e => e.currentTarget.style.background = 'transparent'}
                >
                  <td style={{ padding: '14px 20px', fontWeight: 500 }}>{livro.titulo}</td>
                  <td style={{ padding: '14px 20px', color: 'var(--text-muted)' }}>{livro.autor}</td>
                  <td style={{ padding: '14px 20px' }}>
                    <span style={{
                      background: 'var(--surface3)', border: '1px solid var(--border)',
                      borderRadius: 6, padding: '2px 10px', fontSize: 12, color: 'var(--accent)',
                    }}>{livro.corredor}</span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Formulário */}
      <div className="card" style={{ position: 'sticky', top: 0 }}>
        <h3 style={{ fontSize: 16, marginBottom: 20 }}>➕ Novo livro</h3>
        <form onSubmit={handleSubmit}>
          <div className="field">
            <label>Título</label>
            <input placeholder="Dom Casmurro" value={titulo} onChange={e => setTitulo(e.target.value)} />
          </div>
          <div className="field">
            <label>Autor</label>
            <input placeholder="Machado de Assis" value={autor} onChange={e => setAutor(e.target.value)} />
          </div>
          <div className="field">
            <label>Corredor</label>
            <input placeholder="A1" value={corredor} onChange={e => setCorredor(e.target.value)} />
          </div>
          {erro && <p className="msg-error">{erro}</p>}
          {sucesso && <p className="msg-success">{sucesso}</p>}
          <button type="submit" className="btn-primary" style={{ width: '100%', marginTop: 4 }} disabled={loading}>
            {loading ? 'Salvando…' : 'Cadastrar livro'}
          </button>
        </form>
      </div>
    </div>
  )
}
