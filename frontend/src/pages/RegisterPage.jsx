import { useState } from 'react'
import { useNavigate, Link } from 'react-router-dom'
import axios from 'axios'

export default function RegisterPage() {
  const [nome, setNome] = useState('')
  const [usuario, setUsuario] = useState('')
  const [senha, setSenha] = useState('')
  const [erro, setErro] = useState('')
  const [loading, setLoading] = useState(false)
  const navigate = useNavigate()

  async function handleSubmit(e) {
    e.preventDefault()
    setErro('')
    setLoading(true)
    try {
      await axios.post('/auth/register', { nome, usuario, senha })
      navigate('/login')
    } catch (error) {
      setErro(error.response?.data?.detail || 'Erro ao cadastrar')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div style={{
      minHeight: '100vh', display: 'flex',
      alignItems: 'center', justifyContent: 'center',
      background: 'var(--bg)',
    }}>
      <div style={{ width: '100%', maxWidth: 400 }}>
        <div style={{ textAlign: 'center', marginBottom: 40 }}>
          <div style={{ fontSize: 48, marginBottom: 12 }}>📖</div>
          <h1 style={{ fontSize: 28, color: 'var(--accent)', marginBottom: 6 }}>Biblioteca</h1>
          <p style={{ color: 'var(--text-muted)', fontSize: 14 }}>Criar nova conta de funcionário</p>
        </div>

        <div className="card">
          <h2 style={{ fontSize: 20, marginBottom: 24 }}>Cadastro</h2>
          <form onSubmit={handleSubmit}>
            <div className="field">
              <label>Nome completo</label>
              <input type="text" placeholder="Ana Julia" value={nome} onChange={e => setNome(e.target.value)} autoFocus />
            </div>
            <div className="field">
              <label>Usuário</label>
              <input type="text" placeholder="ana.julia" value={usuario} onChange={e => setUsuario(e.target.value)} />
            </div>
            <div className="field">
              <label>Senha</label>
              <input type="password" placeholder="••••••••" value={senha} onChange={e => setSenha(e.target.value)} />
            </div>
            {erro && <p className="msg-error">{erro}</p>}
            <button
              type="submit"
              className="btn-primary"
              style={{ width: '100%', marginTop: 8, padding: '12px' }}
              disabled={loading}
            >
              {loading ? 'Cadastrando…' : 'Criar conta'}
            </button>
          </form>
          <p style={{ textAlign: 'center', marginTop: 20, fontSize: 13, color: 'var(--text-muted)' }}>
            Já tem conta? <Link to="/login">Entrar</Link>
          </p>
        </div>
      </div>
    </div>
  )
}
