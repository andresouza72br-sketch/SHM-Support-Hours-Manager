import { useState } from 'react'
import { useParams, Link } from 'react-router-dom'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { Plus, Send, Trash2, Clock, MessageSquare, Loader2, Calendar, AlertTriangle, Ban } from 'lucide-react'
import { AppLayout } from '../components/layout/AppLayout'
import { ConfirmModal } from '../components/ui/ConfirmModal'
import { ModalAgendamento } from '../components/schedule/ModalAgendamento'
import { clientService } from '../api/client'
import { useAuth } from '../contexts/AuthContext'
import { useToast } from '../contexts/ToastContext'
import type { Tarefa } from '../types'

export function ExecucaoCicloPage() {
  const { id } = useParams<{ id: string }>()
  const { user } = useAuth()
  const toast = useToast()
  const queryClient = useQueryClient()

  const [descricaoTarefa, setDescricaoTarefa] = useState('')
  const [horasRealizadas, setHorasRealizadas] = useState('1.0')
  const [tarefaParaExcluir, setTarefaParaExcluir] = useState<Tarefa | null>(null)
  const [showSolicitarAceiteModal, setShowSolicitarAceiteModal] = useState(false)
  const [justificativaExcedente, setJustificativaExcedente] = useState('')
  const [showCancelarCicloModal, setShowCancelarCicloModal] = useState(false)
  const [justificativaCancelamento, setJustificativaCancelamento] = useState('')
  const [modalAgendamentoOpen, setModalAgendamentoOpen] = useState(false)

  const { data: ciclo, isLoading } = useQuery({
    queryKey: ['ciclo_detail', id],
    queryFn: () => (id ? clientService.ciclos.get(Number(id)) : null),
    enabled: Boolean(id),
    refetchInterval: 5000,
  })

  const { data: rawComentarios } = useQuery({
    queryKey: ['comentarios', id],
    queryFn: () => (id ? clientService.comunicacao.list(Number(id)) : Promise.resolve([])),
    enabled: Boolean(id),
    refetchInterval: 5000,
  })

  const comentarios = Array.isArray(rawComentarios) ? rawComentarios : []
  const totalComentarios = comentarios.reduce((acc, c) => acc + 1 + (c.respostas?.length || 0), 0)

  const addTarefaMutation = useMutation({
    mutationFn: (data: Partial<Tarefa>) => clientService.tarefas.create(data),
    onSuccess: () => {
      setDescricaoTarefa('')
      setHorasRealizadas('1.0')
      queryClient.invalidateQueries({ queryKey: ['ciclo_detail', id] })
      toast.success('Apontamento de horas lançado com sucesso!', 'Tarefa Registrada')
    },
    onError: () => toast.error('Erro ao registrar tarefa.', 'Falha'),
  })

  const deleteTarefaMutation = useMutation({
    mutationFn: (tarefaId: number) => clientService.tarefas.delete(tarefaId),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['ciclo_detail', id] })
      toast.info('Apontamento de tarefa excluído com sucesso.', 'Tarefa Excluída')
      setTarefaParaExcluir(null)
    },
    onError: () => toast.error('Erro ao excluir tarefa.', 'Falha'),
  })

  const solicitarAceiteMutation = useMutation({
    mutationFn: (justificativa?: string) =>
      id ? clientService.ciclos.solicitarAceite(Number(id), justificativa) : Promise.reject(),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['ciclo_detail', id] })
      toast.success('Solicitação de aceite enviada ao cliente com sucesso!', 'Aceite Solicitado')
      setShowSolicitarAceiteModal(false)
      setJustificativaExcedente('')
    },
    onError: (err: unknown) => {
      const detail = (err as { response?: { data?: { detail?: string } } })?.response?.data?.detail
      toast.error(detail || 'Erro ao solicitar aceite.', 'Falha')
    },
  })

  const cancelarCicloMutation = useMutation({
    mutationFn: (justificativa: string) =>
      id ? clientService.ciclos.cancelar(Number(id), justificativa) : Promise.reject(),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['ciclo_detail', id] })
      queryClient.invalidateQueries({ queryKey: ['pedidos'] })
      toast.success('Ciclo cancelado com sucesso.', 'Ciclo Cancelado')
      setShowCancelarCicloModal(false)
      setJustificativaCancelamento('')
    },
    onError: (err: unknown) => {
      const detail = (err as { response?: { data?: { detail?: string } } })?.response?.data?.detail
      toast.error(detail || 'Erro ao cancelar ciclo.', 'Falha')
    },
  })

  if (isLoading) {
    return (
      <AppLayout showSidebar={false}>
        <div className="p-12 text-center text-slate-400 font-semibold">Carregando ciclo...</div>
      </AppLayout>
    )
  }

  if (!ciclo) {
    return (
      <AppLayout showSidebar={false}>
        <div className="p-12 text-center text-rose-500 font-bold">Ciclo não encontrado.</div>
      </AppLayout>
    )
  }

  const tarefas = Array.isArray(ciclo.tarefas) ? ciclo.tarefas : []
  const horasEstimadasNum = Number(ciclo.horas_estimadas || 0)
  const horasRealizadasNum = Number(ciclo.horas_realizadas || 0)
  const limiteTolerancia = horasEstimadasNum * 1.3
  const excedeTolerancia = horasEstimadasNum > 0 && horasRealizadasNum > limiteTolerancia

  return (
    <AppLayout showSidebar={false}>
      <div className="max-w-7xl mx-auto space-y-6">
        {/* Header Title & Top Actions */}
        <div className="flex flex-col sm:flex-row sm:items-start justify-between gap-4">
          <div>
            <div className="flex items-center gap-2">
              <span className="text-xs font-mono font-bold bg-indigo-100 dark:bg-indigo-950 text-indigo-800 dark:text-indigo-300 px-2.5 py-1 rounded-md border border-indigo-200 dark:border-indigo-800">
                Operação SHM
              </span>
              <span className="text-xs font-bold text-slate-400">•</span>
              <span className="text-xs font-bold text-slate-600 dark:text-slate-400">
                Execução de Ciclos & Apontamentos
              </span>
            </div>
            <h1 className="text-2xl sm:text-3xl font-black text-slate-900 dark:text-white tracking-tight mt-1 flex items-center gap-2 flex-wrap">
              <span>Execução de {ciclo.tipo_display}</span>
              <span className="text-xs font-black px-3 py-1 bg-indigo-50 dark:bg-indigo-950/60 text-indigo-700 dark:text-indigo-300 rounded-lg uppercase tracking-wider border border-indigo-200 dark:border-indigo-800/60 self-center">
                {ciclo.status_display}
              </span>
            </h1>
            <p className="text-xs text-slate-600 dark:text-slate-400 font-semibold mt-0.5">
              Manutenção de pedidos, gestão de ciclos, arquivos e lançamento de horas técnicas
            </p>

            {/* Badges de Identificação */}
            <div className="flex items-center gap-2 mt-3 flex-wrap">
              <span className="text-xs font-mono font-black bg-indigo-100 dark:bg-indigo-950/80 text-indigo-950 dark:text-indigo-300 px-2.5 py-1 rounded-md border border-indigo-300 dark:border-indigo-800/60">
                {ciclo.pedido_protocolo || `Pedido #${ciclo.pedido}`}
              </span>
              {ciclo.pedido_assunto && (
                <span className="text-xs font-bold text-slate-700 dark:text-slate-300 bg-slate-100 dark:bg-slate-800/90 px-2.5 py-1 rounded-md border border-slate-200 dark:border-slate-700/60 truncate max-w-sm" title={ciclo.pedido_assunto}>
                  {ciclo.pedido_assunto}
                </span>
              )}
            </div>

            {ciclo.contexto && (
              <p className="text-sm text-slate-600 dark:text-slate-400 font-medium mt-3 leading-relaxed bg-white/70 dark:bg-slate-800/70 p-3.5 rounded-2xl border border-slate-200 dark:border-slate-700/60 max-w-2xl">
                {ciclo.contexto}
              </p>
            )}
          </div>

          <div className="flex flex-col sm:flex-row gap-3 items-start sm:items-center self-start sm:self-auto shrink-0 mt-1">
            <div className="bg-white dark:bg-slate-900 border border-indigo-200 dark:border-indigo-800/60 px-4 py-2.5 rounded-2xl flex flex-col items-center justify-center min-w-[120px] shadow-2xs">
              <span className="text-[10px] font-black uppercase text-indigo-700 dark:text-indigo-400 tracking-wider">Orçamento Aprovado</span>
              <span className="text-xl font-black text-slate-900 dark:text-white">{Number(ciclo.horas_estimadas).toFixed(1)}h</span>
            </div>

            <button
              onClick={() => setModalAgendamentoOpen(true)}
              className="inline-flex items-center gap-2 bg-indigo-50 dark:bg-indigo-950/60 hover:bg-indigo-100 dark:hover:bg-indigo-900/60 text-indigo-700 dark:text-indigo-300 font-black text-xs px-4 py-3 rounded-2xl border border-indigo-200 dark:border-indigo-800 shadow-2xs transition cursor-pointer"
              title="Agendar sessão de alinhamento ou homologação via Google Meet"
            >
              <Calendar className="w-4 h-4 text-indigo-600 dark:text-indigo-400" />
              <span>Agendar Reunião</span>
            </button>

            <Link
              to={`/pedidos/${ciclo.pedido}?ciclo=${ciclo.id}`}
              className="inline-flex items-center gap-2 bg-white dark:bg-slate-800 hover:bg-slate-50 dark:hover:bg-slate-750 text-slate-700 dark:text-slate-200 font-black text-xs px-4 py-3 rounded-2xl border border-slate-300 dark:border-slate-700 shadow-2xs transition cursor-pointer"
              title={`${totalComentarios} comentário(s) neste ciclo`}
            >
              <MessageSquare className="w-4 h-4 text-indigo-600 dark:text-indigo-400" />
              <span>Ver Comentários</span>
              <span className="bg-indigo-50 dark:bg-indigo-950/60 text-indigo-700 dark:text-indigo-300 text-[11px] font-black px-2 py-0.5 rounded-full border border-indigo-200 dark:border-indigo-800/60">
                {totalComentarios}
              </span>
            </Link>
          </div>
        </div>

        <div className="bg-white dark:bg-slate-900 p-6 sm:p-8 rounded-3xl border border-slate-200/90 dark:border-slate-800 shadow-xs space-y-5 transition-colors">
          <div className="flex items-center gap-2 font-extrabold text-sm text-slate-900 dark:text-white">
            <Clock className="w-4 h-4 text-indigo-600 dark:text-indigo-400" />
            <span>Apontar Nova Tarefa / Horas Gastas</span>
          </div>
          <div className="grid grid-cols-1 sm:grid-cols-4 gap-3">
            <div className="sm:col-span-3">
              <input
                type="text"
                value={descricaoTarefa}
                onChange={(e) => setDescricaoTarefa(e.target.value)}
                placeholder="Descreva a atividade técnica realizada..."
                className="w-full text-xs sm:text-sm bg-slate-50 dark:bg-slate-800 border border-slate-300/80 dark:border-slate-700 rounded-2xl p-3.5 focus:ring-2 focus:ring-indigo-500 focus:outline-none font-medium text-slate-800 dark:text-slate-100"
              />
            </div>
            <div>
              <input
                type="number"
                step="0.5"
                value={horasRealizadas}
                onChange={(e) => setHorasRealizadas(e.target.value)}
                placeholder="Horas gastas"
                className="w-full text-xs sm:text-sm bg-slate-50 dark:bg-slate-800 border border-slate-300/80 dark:border-slate-700 rounded-2xl p-3.5 focus:ring-2 focus:ring-indigo-500 focus:outline-none font-bold text-slate-800 dark:text-slate-100"
              />
            </div>
          </div>
          <div className="flex justify-end">
            <button
              disabled={!descricaoTarefa.trim() || addTarefaMutation.isPending}
              onClick={() => {
                addTarefaMutation.mutate({
                  ciclo: ciclo.id,
                  descricao: descricaoTarefa.trim(),
                  horas_realizadas: Number(horasRealizadas),
                  status: 'realizada',
                  operador: user?.id,
                })
              }}
              className="inline-flex items-center gap-2 bg-indigo-600 hover:bg-indigo-700 text-white font-extrabold text-xs px-5 py-3 rounded-2xl shadow-md transition disabled:opacity-50 disabled:cursor-wait cursor-pointer"
            >
              {addTarefaMutation.isPending ? (
                <>
                  <Loader2 className="w-4 h-4 animate-spin" />
                  <span>Registrando Tarefa...</span>
                </>
              ) : (
                <>
                  <Plus className="w-4 h-4" />
                  <span>Registrar Tarefa</span>
                </>
              )}
            </button>
          </div>
        </div>

        <div className="bg-white dark:bg-slate-900 rounded-3xl border border-slate-200/90 dark:border-slate-800 overflow-hidden shadow-xs transition-colors">
          <div className="p-5 bg-slate-50/80 dark:bg-slate-800/80 border-b border-slate-100 dark:border-slate-800 flex items-center justify-between">
            <span className="font-extrabold text-sm text-slate-900 dark:text-white">Tarefas Apontadas ({tarefas.length})</span>
            <span className="text-xs font-black text-indigo-700 dark:text-indigo-300 bg-indigo-50 dark:bg-indigo-950/60 px-3 py-1 rounded-full border border-indigo-200 dark:border-indigo-800/60">
              Total Gasto: {Number(ciclo.horas_realizadas).toFixed(1)}h
            </span>
          </div>
          <div className="divide-y divide-slate-100 dark:divide-slate-800">
            {tarefas.map((t) => (
              <div key={t.id} className="p-5 flex items-center justify-between gap-4 hover:bg-slate-50/60 dark:hover:bg-slate-800/50 transition">
                <div className="space-y-0.5">
                  <div className="font-bold text-sm text-slate-900 dark:text-slate-100">{t.descricao}</div>
                  <div className="text-xs text-slate-400 dark:text-slate-400 font-medium">Status: {t.status_display}</div>
                </div>
                <div className="flex items-center gap-4">
                  <span className="font-black text-sm text-slate-900 dark:text-slate-100 bg-slate-100 dark:bg-slate-800 px-3 py-1 rounded-lg border border-slate-200/60 dark:border-slate-700">
                    {Number(t.horas_realizadas).toFixed(1)}h
                  </span>
                  <button
                    disabled={deleteTarefaMutation.isPending && (deleteTarefaMutation.variables as any) === t.id}
                    onClick={() => setTarefaParaExcluir(t)}
                    className="p-2 text-slate-400 hover:text-rose-600 dark:hover:text-rose-400 hover:bg-rose-50 dark:hover:bg-rose-950/40 rounded-xl transition cursor-pointer disabled:opacity-50"
                    title="Excluir Apontamento"
                  >
                    {deleteTarefaMutation.isPending && (deleteTarefaMutation.variables as any) === t.id ? (
                      <Loader2 className="w-4 h-4 animate-spin text-rose-600" />
                    ) : (
                      <Trash2 className="w-4 h-4" />
                    )}
                  </button>
                </div>
              </div>
            ))}

            {tarefas.length === 0 && (
              <div className="p-8 text-center text-slate-400 dark:text-slate-500 text-xs italic">
                Nenhum apontamento lançado até o momento.
              </div>
            )}
          </div>
        </div>

        <div className="flex flex-wrap justify-end gap-3 pt-4">
          {ciclo.status !== 'aceito' && ciclo.status !== 'cancelado' && (
            <button
              type="button"
              disabled={cancelarCicloMutation.isPending}
              onClick={() => setShowCancelarCicloModal(true)}
              className="inline-flex items-center gap-2 bg-rose-50 hover:bg-rose-100 dark:bg-rose-950/40 dark:hover:bg-rose-900/50 text-rose-700 dark:text-rose-300 border border-rose-200 dark:border-rose-800 font-bold text-sm px-5 py-3.5 rounded-2xl transition cursor-pointer disabled:opacity-60"
            >
              <Ban className="w-4 h-4" />
              <span>Cancelar Ciclo</span>
            </button>
          )}
          <button
            disabled={solicitarAceiteMutation.isPending || ciclo.status === 'aceito' || ciclo.status === 'cancelado'}
            onClick={() => setShowSolicitarAceiteModal(true)}
            className="inline-flex items-center gap-2 bg-gradient-to-r from-emerald-600 to-teal-600 hover:from-emerald-500 hover:to-teal-500 text-white font-extrabold text-sm px-7 py-3.5 rounded-2xl shadow-lg shadow-emerald-500/20 transition cursor-pointer disabled:opacity-50 disabled:cursor-not-allowed"
          >
            {solicitarAceiteMutation.isPending ? (
              <>
                <Loader2 className="w-4 h-4 animate-spin" />
                <span>Solicitando Aceite do Cliente...</span>
              </>
            ) : (
              <>
                <Send className="w-4 h-4" />
                <span>Finalizar & Solicitar Aceite do Cliente ({Number(ciclo.horas_realizadas).toFixed(1)}h)</span>
              </>
            )}
          </button>
        </div>

        {/* Modal de Confirmação: Excluir Apontamento */}
        <ConfirmModal
          isOpen={Boolean(tarefaParaExcluir)}
          onClose={() => setTarefaParaExcluir(null)}
          onConfirm={() => {
            if (tarefaParaExcluir) {
              deleteTarefaMutation.mutate(tarefaParaExcluir.id)
            }
          }}
          title="Excluir Apontamento de Horas"
          badge={tarefaParaExcluir ? `${Number(tarefaParaExcluir.horas_realizadas).toFixed(1)}h` : undefined}
          variant="danger"
          icon={Trash2}
          confirmText="Confirmar Exclusão"
          isLoading={deleteTarefaMutation.isPending}
          description={
            tarefaParaExcluir ? (
              <p>
                Tem certeza que deseja excluir o apontamento <strong>"{tarefaParaExcluir.descricao}"</strong>? As <strong>{Number(tarefaParaExcluir.horas_realizadas).toFixed(1)}h</strong> lançadas serão estornadas do total do ciclo.
              </p>
            ) : undefined
          }
        />

        {/* Modal de Confirmação: Solicitar Aceite */}
        <ConfirmModal
          isOpen={showSolicitarAceiteModal}
          onClose={() => {
            setShowSolicitarAceiteModal(false)
            setJustificativaExcedente('')
          }}
          onConfirm={() =>
            solicitarAceiteMutation.mutate(excedeTolerancia ? justificativaExcedente.trim() : '')
          }
          title="Solicitar Aceite do Cliente"
          badge={ciclo ? `${horasRealizadasNum.toFixed(1)}h Realizadas` : undefined}
          variant={excedeTolerancia ? 'warning' : 'success'}
          icon={excedeTolerancia ? AlertTriangle : Send}
          confirmText={excedeTolerancia ? 'Justificar Exceção e Enviar' : 'Confirmar e Enviar'}
          confirmDisabled={excedeTolerancia && !justificativaExcedente.trim()}
          isLoading={solicitarAceiteMutation.isPending}
          description={
            <div className="space-y-3">
              <p>
                Deseja concluir a execução deste ciclo e enviar a solicitação de aceite formal para o cliente?
              </p>

              {excedeTolerancia && (
                <div className="p-3.5 bg-amber-50 dark:bg-amber-950/40 border border-amber-200 dark:border-amber-800 rounded-xl space-y-2 text-left">
                  <div className="flex items-center gap-2 text-amber-800 dark:text-amber-400 text-xs font-black">
                    <AlertTriangle className="w-4 h-4 text-amber-600 dark:text-amber-400 shrink-0" />
                    <span>Exceção de Tolerância — Horas Acima de +30%</span>
                  </div>
                  <p className="text-[11px] text-amber-900 dark:text-amber-200 leading-relaxed">
                    As horas realizadas (<strong>{horasRealizadasNum.toFixed(1)}h</strong>) excedem o orçamento aprovado (<strong>{horasEstimadasNum.toFixed(1)}h</strong>) acrescido da margem de 30% (<strong>{limiteTolerancia.toFixed(1)}h</strong>). Informe a justificativa técnica obrigatória (gravada na auditoria forense N1):
                  </p>
                  <textarea
                    rows={3}
                    value={justificativaExcedente}
                    onChange={(e) => setJustificativaExcedente(e.target.value)}
                    placeholder="Descreva o motivo técnico do excedente de horas..."
                    className="w-full text-xs p-2.5 border border-amber-300 dark:border-amber-700 rounded-lg bg-white dark:bg-slate-900 text-slate-800 dark:text-slate-100 font-medium focus:ring-2 focus:ring-amber-500 focus:outline-none"
                  />
                </div>
              )}

              <div className="p-3 bg-emerald-50 dark:bg-emerald-950/40 rounded-xl border border-emerald-200 dark:border-emerald-800 text-[11px] text-emerald-900 dark:text-emerald-200 leading-relaxed">
                ✉️ <strong>Disparo Automático:</strong> Um Magic Link seguro de aprovação será enviado ao gestor do cliente com o detalhamento das <strong>{horasRealizadasNum.toFixed(1)}h</strong> executadas.
              </div>
            </div>
          }
        />

        {/* Modal de Confirmação: Cancelar Ciclo (GAP-M01) */}
        <ConfirmModal
          isOpen={showCancelarCicloModal}
          onClose={() => {
            setShowCancelarCicloModal(false)
            setJustificativaCancelamento('')
          }}
          onConfirm={() => cancelarCicloMutation.mutate(justificativaCancelamento.trim())}
          title="Cancelar Ciclo"
          badge={`Ciclo #${ciclo.id}`}
          variant="danger"
          icon={Ban}
          confirmText="Confirmar Cancelamento"
          confirmDisabled={!justificativaCancelamento.trim()}
          isLoading={cancelarCicloMutation.isPending}
          description={
            <div className="space-y-3 text-left">
              <p>
                Esta ação marcará o ciclo como <strong>Cancelado</strong> e recalculará automaticamente o status do pedido (caso todos os ciclos fiquem cancelados, o pedido também será cancelado).
              </p>
              <textarea
                rows={3}
                value={justificativaCancelamento}
                onChange={(e) => setJustificativaCancelamento(e.target.value)}
                placeholder="Informe a justificativa obrigatória para cancelar este ciclo..."
                className="w-full text-xs p-2.5 border border-rose-300 dark:border-rose-700 rounded-lg bg-white dark:bg-slate-900 text-slate-800 dark:text-slate-100 font-medium focus:ring-2 focus:ring-rose-500 focus:outline-none"
              />
            </div>
          }
        />

        {/* Modal de Agendamento */}
        {ciclo && (
          <ModalAgendamento
            isOpen={modalAgendamentoOpen}
            onClose={() => setModalAgendamentoOpen(false)}
            clienteId={ciclo.cliente_id || (user?.cliente ?? undefined)}
            clienteNome={ciclo.cliente_nome || undefined}
            pedidoId={Number(ciclo.pedido)}
            pedidoProtocolo={ciclo.pedido_protocolo}
            pedidoAssunto={ciclo.pedido_assunto}
            cicloId={ciclo.id}
            cicloTipo={ciclo.tipo_display}
            tipoSugerido="homologacao"
            tituloSugerido={`Homologação de Entrega - ${ciclo.pedido_protocolo || `Ciclo #${ciclo.id}`}`}
            onAgendado={() => {
              toast.success('Sessão de homologação agendada e sincronizada com o Google Meet!', 'Agendado')
            }}
          />
        )}
      </div>
    </AppLayout>
  )
}