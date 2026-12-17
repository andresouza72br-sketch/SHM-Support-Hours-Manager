import React, { Suspense, lazy } from 'react'
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom'
import { ThemeProvider } from './contexts/ThemeContext'
import { AuthProvider, useAuth } from './contexts/AuthContext'
import { ToastProvider } from './contexts/ToastContext'
import { LoginPage } from './pages/LoginPage'
import { DashboardPage } from './pages/DashboardPage'

// Lazy-loading das rotas secundárias para reduzir o bundle inicial da SPA (GAP-X02)
const DetalhePedidoPage = lazy(() => import('./pages/DetalhePedidoPage').then(m => ({ default: m.DetalhePedidoPage })))
const NovoPedidoPage = lazy(() => import('./pages/NovoPedidoPage').then(m => ({ default: m.NovoPedidoPage })))
const ExtratoContratoPage = lazy(() => import('./pages/ExtratoContratoPage').then(m => ({ default: m.ExtratoContratoPage })))
const AdminDashboardPage = lazy(() => import('./pages/AdminDashboardPage').then(m => ({ default: m.AdminDashboardPage })))
const AnalisePedidoPage = lazy(() => import('./pages/AnalisePedidoPage').then(m => ({ default: m.AnalisePedidoPage })))
const ExecucaoCicloPage = lazy(() => import('./pages/ExecucaoCicloPage').then(m => ({ default: m.ExecucaoCicloPage })))
const ContratosPage = lazy(() => import('./pages/ContratosPage').then(m => ({ default: m.ContratosPage })))
const ClientesPage = lazy(() => import('./pages/ClientesPage').then(m => ({ default: m.ClientesPage })))
const MagicLinkPage = lazy(() => import('./pages/MagicLinkPage').then(m => ({ default: m.MagicLinkPage })))
const ConfirmarNotificacaoPage = lazy(() => import('./pages/ConfirmarNotificacaoPage').then(m => ({ default: m.ConfirmarNotificacaoPage })))
const AceiteContratoPage = lazy(() => import('./pages/AceiteContratoPage').then(m => ({ default: m.AceiteContratoPage })))
const AceiteClientePage = lazy(() => import('./pages/AceiteClientePage').then(m => ({ default: m.AceiteClientePage })))
const ConfiguracoesNotificacoesPage = lazy(() => import('./pages/ConfiguracoesNotificacoesPage').then(m => ({ default: m.ConfiguracoesNotificacoesPage })))
const DocumentacaoAuditoriaPage = lazy(() => import('./pages/DocumentacaoAuditoriaPage').then(m => ({ default: m.DocumentacaoAuditoriaPage })))
const DocumentacaoStoragePage = lazy(() => import('./pages/DocumentacaoStoragePage').then(m => ({ default: m.DocumentacaoStoragePage })))
const SchedulePage = lazy(() => import('./pages/SchedulePage').then(m => ({ default: m.SchedulePage })))
const PerfilPage = lazy(() => import('./pages/PerfilPage').then(m => ({ default: m.PerfilPage })))
const ConfiguracoesSistemaPage = lazy(() => import('./pages/ConfiguracoesSistemaPage').then(m => ({ default: m.ConfiguracoesSistemaPage })))
const LogHashChainingPage = lazy(() => import('./pages/LogHashChainingPage').then(m => ({ default: m.LogHashChainingPage })))
const ConfiguracoesBrandingPage = lazy(() => import('./pages/ConfiguracoesBrandingPage').then(m => ({ default: m.ConfiguracoesBrandingPage })))

function PageLoader() {
  return (
    <div className="min-h-screen flex items-center justify-center font-bold text-slate-400">
      Carregando SHM...
    </div>
  )
}





function ProtectedRoute({ children }: { children: React.ReactNode }) {
  const { user, loading } = useAuth()
  if (loading) return <div className="min-h-screen flex items-center justify-center font-bold text-slate-400">Carregando SHM...</div>
  if (!user) return <Navigate to="/login" replace />
  return <>{children}</>
}

export function EmpresaRoute({ children }: { children: React.ReactNode }) {
  const { user, loading, isEmpresa } = useAuth()
  if (loading) return <div className="min-h-screen flex items-center justify-center font-bold text-slate-400">Carregando SHM...</div>
  if (!user) return <Navigate to="/login" replace />
  if (!isEmpresa) return <Navigate to="/dashboard" replace />
  return <>{children}</>
}

function PublicOnlyRoute({ children }: { children: React.ReactNode }) {
  const { user, loading } = useAuth()
  if (loading) return <div className="min-h-screen flex items-center justify-center font-bold text-slate-400">Carregando SHM...</div>
  if (user) return <Navigate to="/dashboard" replace />
  return <>{children}</>
}

export default function App() {
  return (
    <ThemeProvider>
      <BrowserRouter>
        <ToastProvider>
          <AuthProvider>
            <Suspense fallback={<PageLoader />}>
            <Routes>
              <Route path="/" element={<Navigate to="/dashboard" replace />} />
              <Route path="/login" element={<PublicOnlyRoute><LoginPage /></PublicOnlyRoute>} />
              <Route path="/dashboard" element={<ProtectedRoute><DashboardPage /></ProtectedRoute>} />
              <Route path="/pedidos/novo" element={<ProtectedRoute><NovoPedidoPage /></ProtectedRoute>} />
              <Route path="/pedidos/:id" element={<ProtectedRoute><DetalhePedidoPage /></ProtectedRoute>} />
              <Route path="/contratos" element={<ProtectedRoute><ContratosPage /></ProtectedRoute>} />
              <Route path="/contratos/:id/extrato" element={<ProtectedRoute><ExtratoContratoPage /></ProtectedRoute>} />
              <Route path="/clientes" element={<ProtectedRoute><ClientesPage /></ProtectedRoute>} />
              <Route path="/schedule" element={<ProtectedRoute><SchedulePage /></ProtectedRoute>} />
              <Route path="/perfil" element={<ProtectedRoute><PerfilPage /></ProtectedRoute>} />
              <Route path="/admin/schedule" element={<Navigate to="/schedule" replace />} />
              <Route path="/admin/dashboard" element={<EmpresaRoute><AdminDashboardPage /></EmpresaRoute>} />
              <Route path="/admin/contratos" element={<EmpresaRoute><ContratosPage /></EmpresaRoute>} />
              <Route path="/admin/clientes" element={<EmpresaRoute><ClientesPage /></EmpresaRoute>} />
              <Route path="/admin/configuracoes/notificacoes" element={<EmpresaRoute><ConfiguracoesNotificacoesPage /></EmpresaRoute>} />
              <Route path="/admin/configuracoes/calendar" element={<EmpresaRoute><ConfiguracoesSistemaPage /></EmpresaRoute>} />
              <Route path="/admin/configuracoes/sistema" element={<Navigate to="/admin/configuracoes/calendar" replace />} />
              <Route path="/admin/configuracoes/branding" element={<EmpresaRoute><ConfiguracoesBrandingPage /></EmpresaRoute>} />
              <Route path="/admin/branding" element={<Navigate to="/admin/configuracoes/branding" replace />} />
              <Route path="/admin/auditoria/hash-chaining" element={<EmpresaRoute><LogHashChainingPage /></EmpresaRoute>} />
              <Route path="/admin/log-hash-chaining" element={<Navigate to="/admin/auditoria/hash-chaining" replace />} />
              <Route path="/admin/pedidos/:id/analise" element={<EmpresaRoute><AnalisePedidoPage /></EmpresaRoute>} />
              <Route path="/admin/ciclos/:id/execucao" element={<EmpresaRoute><ExecucaoCicloPage /></EmpresaRoute>} />
              <Route path="/aceite-contrato/:token" element={<AceiteContratoPage />} />
              <Route path="/publico/contrato/:token" element={<AceiteContratoPage />} />
              <Route path="/aceite-cliente/:token" element={<AceiteClientePage />} />
              <Route path="/publico/cliente/:token" element={<AceiteClientePage />} />
              <Route path="/confirmar-notificacao/:token" element={<ConfirmarNotificacaoPage />} />
              <Route path="/publico/notificacao/:token" element={<ConfirmarNotificacaoPage />} />

              {/* Rotas de Documentação da Auditoria Forense (Protegida e Pública) */}
              <Route path="/documentacao/auditoria-forense" element={<ProtectedRoute><DocumentacaoAuditoriaPage /></ProtectedRoute>} />
              <Route path="/documentacao/auditoria" element={<Navigate to="/documentacao/auditoria-forense" replace />} />
              <Route path="/publico/auditoria-forense" element={<DocumentacaoAuditoriaPage isPublicView={true} />} />

              {/* Rotas de Documentação do Cloud Storage & Google Drive */}
              <Route path="/documentacao/storage" element={<ProtectedRoute><DocumentacaoStoragePage defaultAba="geral" /></ProtectedRoute>} />
              <Route path="/documentacao/drive" element={<Navigate to="/documentacao/storage" replace />} />
              <Route path="/admin/documentacao/storage" element={<EmpresaRoute><DocumentacaoStoragePage defaultAba="admin" /></EmpresaRoute>} />
              <Route path="/admin/storage" element={<Navigate to="/admin/documentacao/storage" replace />} />

              <Route path="/magic-link/:token" element={<MagicLinkPage />} />
              <Route path="/publico/ciclo/:token" element={<MagicLinkPage />} />
              <Route path="*" element={<Navigate to="/dashboard" replace />} />
            </Routes>
            </Suspense>
          </AuthProvider>
        </ToastProvider>
      </BrowserRouter>
    </ThemeProvider>
  )
}