import { useState, useEffect } from 'react'
import api from '../api'

function authHeader() {
  return { Authorization: `Bearer ${localStorage.getItem('token')}` }
}

function normStr(s) {
  return String(s).normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().trim()
}

// Componente de busca isolado para garantir que o estado não vaze
function BuscaInput({ value, onChange }) {
  return (
    <input
      style={{ width: 220 }}
      placeholder="🔍  Buscar por nome…"
      value={value}
      onChange={e => onChange(e.target.value)}
    />
  )
}

export default function ClientesPage() {
  const [clientes, setClientes] = useState([])
  const [busca, setBusca] = useState('')

  // Estados do formulário — completamente separados do estado de busca
  const [formNome, setFormNome] = useState('')
  const [formCpf, setFormCpf] = useState('')
  const [formTelefone, setFormTelefone] = useState('')
  const [erro, setErro] = useState('')
  const [sucesso, setSucesso] = useState('')
  const [loading, setLoading] = useState(false)

  async function fetchClientes() {
    try {
      const { data } = await api.get('/clientes', { headers: authHeader() })
      setClientes(data)
    } catch {}
  }

  useEffect(() => { fetchClientes() }, [])

  async function handleSubmit(e) {
    e.preventDefault()
    setErro('')
    setSucesso('')
    setLoading(true)
    try {
      await api.post('/clientes', { nome: formNome, cpf: formCpf, telefone: formTelefone }, { headers: authHeader() })
      setSucesso('Cliente cadastrado com sucesso!')
      setFormNome('')
      setFormCpf('')
      setFormTelefone('')
      fetchClientes()
    } catch (error) {
      setErro(error.response?.data?.detail || 'Erro ao cadastrar cliente')
    } finally {
      setLoading(false)
    }
  }

  // Filtro por nome — lógica simples e direta
  const filtrados = clientes
    .filter(c => {
      if (!busca.trim()) return true
      return normStr(c.nome).includes(normStr(busca))
    })
    .sort((a, b) => a.nome.localeCompare(b.nome, 'pt-BR'))

  return (
    <div style={{ display: 'grid', gridTemplateColumns: '1fr 320px', gap: 24, alignItems: 'start' }}>

      {/* Lista */}
      <div>
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: 20 }}>
          <div>
            <h1 style={{ fontSize: 24, marginBottom: 4 }}>Clientes</h1>
            <p style={{ color: 'var(--text-muted)', fontSize: 13 }}>
              {busca.trim()
                ? `${filtrados.length} resultado${filtrados.length !== 1 ? 's' : ''} para "${busca}"`
                : `${clientes.length} clientes cadastrados`}
            </p>
          </div>
          <BuscaInput value={busca} onChange={setBusca} />
        </div>

        <div className="card" style={{ padding: 0, overflow: 'auto', maxHeight: '70vh' }}>
          <table style={{ width: '100%', borderCollapse: 'collapse' }}>
            <thead style={{ position: 'sticky', top: 0, background: 'var(--surface1)', zIndex: 1 }}>
              <tr style={{ borderBottom: '1px solid var(--border)' }}>
                {['Nome', 'CPF', 'Telefone'].map(h => (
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
                <tr>
                  <td colSpan={3} style={{ padding: 40, textAlign: 'center', color: 'var(--text-muted)' }}>
                    {busca.trim() ? `Nenhum cliente encontrado para "${busca}".` : 'Nenhum cliente cadastrado ainda.'}
                  </td>
                </tr>
              ) : filtrados.map((c, i) => (
                <tr
                  key={c.id}
                  style={{ borderBottom: i < filtrados.length - 1 ? '1px solid var(--border)' : 'none' }}
                  onMouseEnter={e => e.currentTarget.style.background = 'var(--surface2)'}
                  onMouseLeave={e => e.currentTarget.style.background = 'transparent'}
                >
                  <td style={{ padding: '14px 20px', fontWeight: 500 }}>
                    <span style={{
                      display: 'inline-flex', alignItems: 'center', justifyContent: 'center',
                      width: 32, height: 32, borderRadius: '50%',
                      background: 'var(--surface3)', color: 'var(--accent)',
                      fontSize: 13, fontWeight: 700, marginRight: 10,
                    }}>{c.nome[0]}</span>
                    {c.nome}
                  </td>
                  <td style={{ padding: '14px 20px', color: 'var(--text-muted)', fontFamily: 'monospace', fontSize: 13 }}>
                    {c.cpf.replace(/(\d{3})(\d{3})(\d{3})(\d{2})/, '$1.$2.$3-$4')}
                  </td>
                  <td style={{ padding: '14px 20px', color: 'var(--text-muted)' }}>{c.telefone}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Formulário */}
      <div className="card" style={{ position: 'sticky', top: 0 }}>
        <h3 style={{ fontSize: 16, marginBottom: 20 }}>➕ Novo cliente</h3>
        <form onSubmit={handleSubmit}>
          <div className="field">
            <label>Nome completo</label>
            <input
              placeholder="Maria Silva"
              value={formNome}
              onChange={e => setFormNome(e.target.value)}
            />
          </div>
          <div className="field">
            <label>CPF</label>
            <input
              placeholder="00000000000"
              value={formCpf}
              onChange={e => setFormCpf(e.target.value.replace(/\D/g, '').slice(0, 11))}
            />
          </div>
          <div className="field">
            <label>Telefone</label>
            <input
              placeholder="11 99999-0000"
              value={formTelefone}
              onChange={e => setFormTelefone(e.target.value)}
            />
          </div>
          {erro && <p className="msg-error">{erro}</p>}
          {sucesso && <p className="msg-success">{sucesso}</p>}
          <button
            type="submit"
            className="btn-primary"
            style={{ width: '100%', marginTop: 4 }}
            disabled={loading}
          >
            {loading ? 'Salvando…' : 'Cadastrar cliente'}
          </button>
        </form>
      </div>
    </div>
  )
}
