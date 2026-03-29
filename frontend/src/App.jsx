import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom'
import PrivateRoute from './components/PrivateRoute.jsx'
import Layout from './components/Layout.jsx'
import LoginPage from './pages/LoginPage.jsx'
import RegisterPage from './pages/RegisterPage.jsx'
import LivrosPage from './pages/LivrosPage.jsx'
import ClientesPage from './pages/ClientesPage.jsx'
import ReservasPage from './pages/ReservasPage.jsx'

export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        {/* Rotas públicas */}
        <Route path="/login" element={<LoginPage />} />
        <Route path="/register" element={<RegisterPage />} />

        {/* Rotas protegidas */}
        <Route element={<PrivateRoute />}>
          <Route element={<Layout />}>
            <Route path="/livros" element={<LivrosPage />} />
            <Route path="/clientes" element={<ClientesPage />} />
            <Route path="/reservas" element={<ReservasPage />} />
          </Route>
        </Route>

        {/* Redireciona raiz para /livros */}
        <Route path="/" element={<Navigate to="/livros" replace />} />
      </Routes>
    </BrowserRouter>
  )
}
