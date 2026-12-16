import { useState, useEffect, useRef } from 'react'
import {
  Send,
  Pencil,
  Trash2,
  Check,
  X,
  User as UserIcon,
  Loader2,
  ThumbsUp,
  CornerDownRight,
  Star,
  Paperclip,
  Download,
  Music,
  Image as ImageIcon,
  Archive,
  FileText,
} from 'lucide-react'
import { useMutation, useQueryClient } from '@tanstack/react-query'
import { clientService } from '../../../api/client'
import { useToast } from '../../../contexts/ToastContext'
import { type Ciclo, type Comentario, getUserRoleBadgeInfo } from '../../../types'
import { validarArquivoAnexo } from '../../../utils/fileValidation'

// ─── Helpers ───────────────────────────────────────────────────────────────

export const MAX_ARQUIVOS_COMENTARIO = 3

export function validarArquivo(file: File): string | null {
  return validarArquivoAnexo(file)
}

export function formatarTamanho(bytes: number): string {
  if (!bytes) return '0 B'
  if (bytes < 1024) return `${bytes} B`
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`
  return `${(bytes / (1024 * 1024)).toFixed(1)} MB`
}

export function isAudioFile(nome: string): boolean {
  const ext = nome.split('.').pop()?.toLowerCase() || ''
  return ['mp3', 'wav', 'ogg', 'm4a'].includes(ext)
}

export function isImageFile(nome: string): boolean {
  const ext = nome.split('.').pop()?.toLowerCase() || ''
  return ['png', 'jpg', 'jpeg', 'webp', 'gif', 'svg'].includes(ext)
}

export function getCommentFileIcon(nome: string) {
  const ext = nome.split('.').pop()?.toLowerCase() || ''
  if (isAudioFile(nome)) {
    return <Music className="w-3.5 h-3.5 text-violet-500 shrink-0" />
  }
  if (isImageFile(nome)) {
    return <ImageIcon className="w-3.5 h-3.5 text-emerald-500 shrink-0" />
  }
  if (['zip', 'rar', '7z', 'tar', 'gz'].includes(ext)) {
    return <Archive className="w-3.5 h-3.5 text-amber-500 shrink-0" />
  }
  return <FileText className="w-3.5 h-3.5 text-indigo-500 shrink-0" />
}

export function getCicloStatusDot(status: string) {
  switch (status) {
    case 'aceito':
      return 'bg-emerald-500 ring-2 ring-emerald-300 dark:ring-emerald-900'
    case 'em_execucao':
      return 'bg-indigo-500 ring-2 ring-indigo-300 dark:ring-indigo-900 animate-pulse'
    case 'aguardando_aceite':
      return 'bg-purple-500 ring-2 ring-purple-300 dark:ring-purple-900'
    case 'aguardando_aprovacao':
      return 'bg-sky-500 ring-2 ring-sky-300 dark:ring-sky-900'
    case 'orcado':
      return 'bg-amber-500 ring-2 ring-amber-300 dark:ring-amber-900'
    case 'aprovado':
      return 'bg-teal-500 ring-2 ring-teal-300 dark:ring-teal-900'
    case 'cancelado':
      return 'bg-rose-500 ring-2 ring-rose-300 dark:ring-rose-900'
    default:
      return 'bg-slate-400 ring-2 ring-slate-300 dark:ring-slate-700'
  }
}

export function formatDate(dateStr?: string | null) {
  if (!dateStr) return '-'
  return new Date(dateStr).toLocaleDateString('pt-BR', {
    day: '2-digit', month: '2-digit', year: 'numeric',
    hour: '2-digit', minute: '2-digit',
  })
}

// ─── Star Rating Widget ─────────────────────────────────────────────────────

export function StarRating({ value, onChange, size = 'md' }: { value: number; onChange: (n: number) => void; size?: 'sm' | 'md' }) {
  const [hovered, setHovered] = useState(0)
  const sz = size === 'sm' ? 'w-5 h-5' : 'w-7 h-7'
  return (
    <div className="flex items-center gap-1">
      {[1, 2, 3, 4, 5].map((n) => (
        <button
          key={n}
          type="button"
          onClick={() => onChange(n)}
          onMouseEnter={() => setHovered(n)}
          onMouseLeave={() => setHovered(0)}
          className="transition-transform hover:scale-110 cursor-pointer"
          aria-label={`${n} estrela${n > 1 ? 's' : ''}`}
        >
          <Star
            className={`${sz} transition-colors ${
              n <= (hovered || value)
                ? 'fill-amber-400 text-amber-400'
                : 'fill-transparent text-slate-300 dark:text-slate-600'
            }`}
          />
        </button>
      ))}
    </div>
  )
}

// ─── Avatar helper ─────────────────────────────────────────────────────────

export function CommentAvatar({ avatarUrl, nome }: { avatarUrl?: string | null; nome?: string | null }) {
  if (avatarUrl) {
    return (
      <div className="w-6 h-6 rounded-full overflow-hidden border border-slate-300 dark:border-slate-700 shrink-0 bg-slate-100 dark:bg-slate-800 flex items-center justify-center">
        <img src={avatarUrl} alt={nome || 'Avatar'} referrerPolicy="no-referrer" className="w-full h-full object-cover" />
      </div>
    )
  }
  return (
    <div className="w-6 h-6 rounded-full bg-slate-200 dark:bg-slate-700 text-slate-800 dark:text-slate-200 font-black text-[10px] flex items-center justify-center shrink-0">
      {nome ? nome[0].toUpperCase() : <UserIcon className="w-3 h-3" />}
    </div>
  )
}

// ─── Modal de Avaliação ────────────────────────────────────────────────────

interface AvaliacaoModalProps {
  cicloId: number
  cicloTipo: string
  pedidoProtocolo: string
  onClose: () => void
  onSkip: () => void
}

export function AvaliacaoModal({ cicloId, cicloTipo, pedidoProtocolo, onClose, onSkip }: AvaliacaoModalProps) {
  const toast = useToast()
  const queryClient = useQueryClient()
  const [nota, setNota] = useState(0)
  const [comentario, setComentario] = useState('')

  const avaliarMutation = useMutation({
    mutationFn: () => clientService.ciclos.avaliar(cicloId, { nota, comentario }),
    onSuccess: () => {
      toast.success(`Avaliação de ${nota}⭐ registrada com sucesso!`, 'Obrigado pelo feedback!')
      queryClient.invalidateQueries({ queryKey: ['pedido'] })
      onClose()
    },
    onError: () => toast.error('Erro ao registrar avaliação.', 'Falha'),
  })

  return (
    <div className="fixed inset-0 z-50 bg-slate-950/75 backdrop-blur-sm flex items-center justify-center p-4">
      <div className="bg-white dark:bg-slate-900 rounded-3xl max-w-md w-full p-6 sm:p-8 shadow-2xl space-y-5 border border-slate-100 dark:border-slate-800">
        {/* Header */}
        <div className="text-center space-y-1">
          <div className="w-12 h-12 rounded-2xl bg-amber-100 dark:bg-amber-950/40 flex items-center justify-center mx-auto text-2xl">
            ⭐
          </div>
          <h3 className="font-black text-slate-900 dark:text-white text-lg">Como foi esse atendimento?</h3>
          <p className="text-xs text-slate-500 dark:text-slate-400 leading-relaxed">
            Ciclo aceito: <strong className="text-slate-700 dark:text-slate-300">{cicloTipo}</strong> — Pedido{' '}
            <strong className="text-slate-700 dark:text-slate-300">{pedidoProtocolo}</strong>
          </p>
        </div>

        {/* Stars */}
        <div className="flex flex-col items-center gap-2">
          <StarRating value={nota} onChange={setNota} />
          {nota > 0 && (
            <p className="text-xs font-bold text-amber-600 dark:text-amber-400">
              {['', 'Muito insatisfeito 😞', 'Insatisfeito 😕', 'Regular 😐', 'Satisfeito 😊', 'Muito satisfeito 😄'][nota]}
            </p>
          )}
        </div>

        {/* Comentário opcional */}
        <div>
          <label className="text-xs font-bold text-slate-700 dark:text-slate-300 mb-1.5 block">
            Comentário <span className="font-normal text-slate-400">(opcional)</span>
          </label>
          <textarea
            rows={3}
            value={comentario}
            onChange={(e) => setComentario(e.target.value)}
            placeholder="Conte mais sobre sua experiência com este atendimento..."
            maxLength={2000}
            className="w-full text-xs p-3.5 border border-slate-300 dark:border-slate-700 rounded-2xl focus:ring-2 focus:ring-amber-400 focus:border-amber-400 focus:outline-none bg-slate-50 dark:bg-slate-800 font-medium text-slate-800 dark:text-slate-100 resize-none"
          />
        </div>

        {/* Botões */}
        <div className="flex justify-end gap-2.5 pt-1">
          <button
            onClick={onSkip}
            className="px-4 py-2 text-xs font-bold text-slate-500 dark:text-slate-400 hover:bg-slate-100 dark:hover:bg-slate-800 rounded-xl cursor-pointer transition"
          >
            Pular por enquanto
          </button>
          <button
            disabled={nota === 0 || avaliarMutation.isPending}
            onClick={() => avaliarMutation.mutate()}
            className="inline-flex items-center gap-2 px-5 py-2 text-xs font-extrabold text-white bg-amber-500 hover:bg-amber-600 rounded-xl disabled:opacity-40 disabled:cursor-not-allowed shadow-sm cursor-pointer transition"
          >
            {avaliarMutation.isPending ? (
              <>
                <Loader2 className="w-3.5 h-3.5 animate-spin" />
                <span>Enviando...</span>
              </>
            ) : (
              <span>Avaliar {nota > 0 ? `(${nota}⭐)` : ''}</span>
            )}
          </button>
        </div>
      </div>
    </div>
  )
}

// ─── Comment Item ──────────────────────────────────────────────────────────

interface CommentItemProps {
  c: Comentario
  user: any
  cicloAtual: Ciclo
  isReply?: boolean
  onRefresh: () => void
  commentsContainerRef?: React.RefObject<HTMLDivElement | null>
}

export function CommentItem({
  c,
  user,
  cicloAtual,
  isReply = false,
  onRefresh,
  commentsContainerRef,
}: CommentItemProps) {
  const toast = useToast()
  const queryClient = useQueryClient()
  const [isEditing, setIsEditing] = useState(false)
  const [editText, setEditText] = useState('')
  const [deletingConfirm, setDeletingConfirm] = useState(false)
  const [replyOpen, setReplyOpen] = useState(false)
  const [replyText, setReplyText] = useState('')
  const [replyArquivos, setReplyArquivos] = useState<File[]>([])
  const replyFileInputRef = useRef<HTMLInputElement>(null)
  const replyInputRef = useRef<HTMLInputElement>(null)
  const replyBoxRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    if (replyOpen && !isReply) {
      // 1. Focar o campo de texto sem jump brusco da página
      replyInputRef.current?.focus({ preventScroll: true })

      // 2. Rolar suavemente o container de comentários para exibir o campo completamente
      const scrollToReply = () => {
        if (replyBoxRef.current && commentsContainerRef?.current) {
          const container = commentsContainerRef.current
          const target = replyBoxRef.current

          const containerRect = container.getBoundingClientRect()
          const targetRect = target.getBoundingClientRect()

          const offsetBottom = targetRect.bottom - containerRect.bottom
          const offsetTop = targetRect.top - containerRect.top

          if (offsetBottom > 0) {
            container.scrollBy({
              top: offsetBottom + 28,
              behavior: 'smooth',
            })
          } else if (offsetTop < 0) {
            container.scrollBy({
              top: offsetTop - 16,
              behavior: 'smooth',
            })
          }

          // Se estiver cortado na janela do navegador
          const windowOffset = targetRect.bottom - window.innerHeight
          if (windowOffset > 0) {
            window.scrollBy({
              top: windowOffset + 32,
              behavior: 'smooth',
            })
          }
        }
      }

      requestAnimationFrame(scrollToReply)
      const t1 = setTimeout(scrollToReply, 50)
      const t2 = setTimeout(scrollToReply, 160)
      return () => {
        clearTimeout(t1)
        clearTimeout(t2)
      }
    }
  }, [replyOpen, isReply, commentsContainerRef])

  const isOwner = Boolean(
    user &&
    (c.autor === user.id ||
      (c.autor_username && c.autor_username === user.username) ||
      (c.autor_nome && user.first_name && c.autor_nome.toLowerCase().includes(user.first_name.toLowerCase())))
  )
  const isUpdated = Boolean(c.atualizado_em && c.criado_em && c.atualizado_em !== c.criado_em)

  const editarMutation = useMutation({
    mutationFn: () => clientService.comunicacao.update(c.id, { texto: editText.trim() }),
    onSuccess: () => { setIsEditing(false); setEditText(''); onRefresh() },
    onError: (err: any) => toast.error(err?.response?.data?.detail || 'Erro ao editar comentário.', 'Falha'),
  })

  const removerAnexoMutation = useMutation({
    mutationFn: (anexoId: string) => clientService.comunicacao.removerAnexo(c.id, anexoId),
    onSuccess: () => {
      onRefresh()
      toast.success('Anexo removido do comentário!', 'Anexo Excluído')
    },
    onError: (err: any) =>
      toast.error(err?.response?.data?.detail || 'Erro ao remover anexo.', 'Falha'),
  })

  const excluirMutation = useMutation({
    mutationFn: () => clientService.comunicacao.delete(c.id),
    onSuccess: () => { setDeletingConfirm(false); onRefresh() },
    onError: (err: any) => toast.error(err?.response?.data?.detail || 'Erro ao excluir comentário.', 'Falha'),
  })

  const reagirMutation = useMutation({
    mutationFn: () => clientService.comunicacao.reagir(c.id, 'like'),
    onSuccess: onRefresh,
    onError: () => toast.error('Erro ao registrar reação.', 'Falha'),
  })

  const responderMutation = useMutation({
    mutationFn: () => {
      const textoFinal = replyText.trim() || (replyArquivos.length > 0 ? 'Arquivo(s) anexado(s)' : '')
      if (replyArquivos.length > 0) {
        const formData = new FormData()
        formData.append('ciclo', String(cicloAtual.id))
        formData.append('texto', textoFinal)
        formData.append('parent', c.id)
        for (const f of replyArquivos) {
          formData.append('arquivos', f)
          formData.append('anexos', f)
        }
        return clientService.comunicacao.create(formData)
      }
      return clientService.comunicacao.create({
        ciclo: cicloAtual.id,
        texto: textoFinal,
        parent: c.id,
      })
    },
    onSuccess: (newReply: any) => {
      setReplyText('')
      setReplyArquivos([])
      setReplyOpen(false)
      if (newReply && cicloAtual) {
        queryClient.setQueryData(['comentarios', cicloAtual.id], (old: any) => {
          if (!Array.isArray(old)) return old
          return old.map((parent: any) => {
            if (parent.id === c.id) {
              const respostas = Array.isArray(parent.respostas) ? parent.respostas : []
              if (!respostas.some((r: any) => r.id === newReply.id)) {
                return { ...parent, respostas: [...respostas, newReply] }
              }
            }
            return parent
          })
        })
      }
      onRefresh()
      toast.success('Resposta publicada!', 'Resposta')
    },
    onError: (err: any) =>
      toast.error(err?.response?.data?.detail || 'Erro ao publicar resposta.', 'Falha'),
  })

  const handleReplyFiles = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (!e.target.files) return
    const selected = Array.from(e.target.files)
    if (replyArquivos.length + selected.length > MAX_ARQUIVOS_COMENTARIO) {
      toast.error(`Você pode anexar no máximo ${MAX_ARQUIVOS_COMENTARIO} arquivos por resposta.`, 'Limite Excedido')
      e.target.value = ''
      return
    }
    for (const f of selected) {
      const err = validarArquivo(f)
      if (err) {
        toast.error(err, 'Arquivo Inválido')
        e.target.value = ''
        return
      }
    }
    setReplyArquivos((prev) => [...prev, ...selected])
    e.target.value = ''
  }

  const indentClass = isReply ? 'ml-6 border-l-2 border-indigo-200 dark:border-indigo-800/50 pl-4' : ''

  return (
    <div className={`space-y-2 ${indentClass}`}>
      {/* Confirm delete modal */}
      {deletingConfirm && (
        <div className="fixed inset-0 z-50 bg-slate-950/70 backdrop-blur-sm flex items-center justify-center p-4">
          <div className="bg-white dark:bg-slate-900 rounded-3xl max-w-sm w-full p-6 shadow-2xl space-y-4 border border-slate-100 dark:border-slate-800">
            <div className="flex items-center gap-2 text-rose-600 dark:text-rose-400 font-extrabold text-base">
              <Trash2 className="w-5 h-5" />
              <span>Excluir Comentário</span>
            </div>
            <p className="text-xs text-slate-600 dark:text-slate-300 leading-relaxed font-medium">
              Tem certeza que deseja apagar este comentário? Todos os arquivos anexados a ele também serão excluídos permanentemente.
            </p>
            <div className="flex justify-end gap-2.5 pt-2">
              <button onClick={() => setDeletingConfirm(false)} className="px-4 py-2 text-xs font-bold text-slate-600 dark:text-slate-300 hover:bg-slate-100 dark:hover:bg-slate-800 rounded-xl cursor-pointer">
                Cancelar
              </button>
              <button
                disabled={excluirMutation.isPending}
                onClick={() => excluirMutation.mutate()}
                className="inline-flex items-center gap-1.5 px-5 py-2 text-xs font-extrabold text-white bg-rose-600 hover:bg-rose-700 rounded-xl disabled:opacity-50 disabled:cursor-wait shadow-sm cursor-pointer"
              >
                {excluirMutation.isPending ? <><Loader2 className="w-3.5 h-3.5 animate-spin" /><span>Excluindo...</span></> : <span>Confirmar Exclusão</span>}
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Comment card */}
      <div className={`p-4 rounded-2xl border text-xs transition duration-150 space-y-2.5 ${
        isOwner
          ? 'bg-indigo-50/70 dark:bg-indigo-950/30 border-indigo-200 dark:border-indigo-800/60 shadow-2xs'
          : 'bg-slate-50 dark:bg-slate-800/60 border-slate-200 dark:border-slate-700/70'
      }`}>
        {/* Header */}
        <div className="flex items-center justify-between gap-2">
          <div className="flex flex-wrap items-center gap-2">
            <CommentAvatar avatarUrl={c.autor_avatar_url} nome={c.autor_nome} />
            <span className="font-black text-slate-900 dark:text-white">{c.autor_nome}</span>
            {(() => {
              const info = getUserRoleBadgeInfo(c.autor_role)
              return (
                <div className="flex items-center gap-1">
                  <span
                    className={`text-[9px] font-black px-1.5 py-0.2 rounded-md border tracking-wider uppercase ${
                      info.org === 'Empresa'
                        ? 'bg-indigo-50 dark:bg-indigo-950/50 text-indigo-700 dark:text-indigo-300 border-indigo-200/80 dark:border-indigo-800/50'
                        : 'bg-sky-50 dark:bg-sky-950/50 text-sky-700 dark:text-sky-300 border-sky-200/80 dark:border-sky-800/50'
                    }`}
                  >
                    {info.org}
                  </span>
                  <span
                    className={`text-[9px] font-black px-1.5 py-0.2 rounded-md border tracking-wider uppercase ${
                      info.roleType === 'Gerente'
                        ? 'bg-violet-100 dark:bg-violet-950/60 text-violet-800 dark:text-violet-300 border-violet-200 dark:border-violet-800/60'
                        : 'bg-slate-100 dark:bg-slate-700 text-slate-700 dark:text-slate-300 border border-slate-200 dark:border-slate-600'
                    }`}
                  >
                    {info.roleType}
                  </span>
                </div>
              )
            })()}
            {isOwner && (
              <span className="text-[9px] bg-indigo-600 text-white font-black px-1.5 py-0.5 rounded uppercase tracking-wider">Você</span>
            )}
          </div>
          <div className="flex items-center gap-2 shrink-0">
            <div className="flex items-center gap-1.5 text-slate-500 dark:text-slate-400 font-mono text-[10px] font-semibold">
              <span>{formatDate(c.criado_em)}</span>
              {isUpdated && <span className="text-slate-500 italic font-sans">(editado)</span>}
            </div>
            {isOwner && !isEditing && (
              <div className="flex items-center gap-1">
                <button
                  onClick={() => { setIsEditing(true); setEditText(c.texto) }}
                  className="p-1 text-slate-500 hover:text-indigo-600 dark:hover:text-indigo-400 hover:bg-indigo-100/60 dark:hover:bg-slate-750 rounded-lg transition cursor-pointer"
                  title="Editar"
                >
                  <Pencil className="w-3.5 h-3.5" />
                </button>
                <button
                  onClick={() => setDeletingConfirm(true)}
                  className="p-1 text-slate-500 hover:text-rose-600 dark:hover:text-rose-400 hover:bg-rose-100/60 dark:hover:bg-rose-950/40 rounded-lg transition cursor-pointer"
                  title="Excluir"
                >
                  <Trash2 className="w-3.5 h-3.5" />
                </button>
              </div>
            )}
          </div>
        </div>

        {/* Content / Edit mode */}
        {isEditing ? (
          <div className="space-y-2 pt-1">
            <textarea
              rows={3}
              value={editText}
              onChange={(e) => setEditText(e.target.value)}
              className="w-full text-xs p-3 bg-white dark:bg-slate-800 border border-indigo-300 dark:border-indigo-600 rounded-xl focus:outline-none focus:ring-2 focus:ring-indigo-500 font-medium text-slate-800 dark:text-slate-100"
            />
            {/* Anexos durante edição (com remoção individual) */}
            {c.anexos && c.anexos.length > 0 && (
              <div className="space-y-1 pt-1">
                <span className="text-[10px] font-black uppercase tracking-wider text-slate-500 dark:text-slate-400">
                  Anexos da mensagem (clique para apagar):
                </span>
                <div className="flex flex-wrap gap-2">
                  {c.anexos.map((anexo) => (
                    <div
                      key={anexo.id}
                      className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-xl bg-rose-50 dark:bg-rose-950/40 border border-rose-200 dark:border-rose-800/60 text-rose-950 dark:text-rose-200 text-xs"
                    >
                      {getCommentFileIcon(anexo.nome_original)}
                      <span className="truncate max-w-[130px] font-semibold" title={anexo.nome_original}>
                        {anexo.nome_original}
                      </span>
                      <button
                        type="button"
                        disabled={removerAnexoMutation.isPending}
                        onClick={() => removerAnexoMutation.mutate(anexo.id)}
                        className="p-0.5 text-rose-600 hover:text-rose-800 dark:text-rose-400 dark:hover:text-rose-200 rounded transition cursor-pointer"
                        title="Apagar este arquivo da mensagem"
                      >
                        <Trash2 className="w-3 h-3" />
                      </button>
                    </div>
                  ))}
                </div>
              </div>
            )}
            <div className="flex justify-end gap-2">
              <button onClick={() => { setIsEditing(false); setEditText('') }} className="inline-flex items-center gap-1 px-3 py-1.5 text-[11px] font-bold text-slate-600 dark:text-slate-300 hover:bg-slate-200/60 dark:hover:bg-slate-700 rounded-lg transition cursor-pointer">
                <X className="w-3 h-3" /><span>Cancelar</span>
              </button>
              <button
                disabled={!editText.trim() || editarMutation.isPending}
                onClick={() => editText.trim() && editarMutation.mutate()}
                className="inline-flex items-center gap-1.5 px-4 py-1.5 text-[11px] font-extrabold text-white bg-indigo-600 hover:bg-indigo-700 rounded-lg shadow-sm transition disabled:opacity-50 disabled:cursor-wait cursor-pointer"
              >
                {editarMutation.isPending ? <><Loader2 className="w-3 h-3 animate-spin" /><span>Salvando...</span></> : <><Check className="w-3 h-3" /><span>Salvar</span></>}
              </button>
            </div>
          </div>
        ) : (
          <div className="space-y-2">
            <p className="text-slate-800 dark:text-slate-200 leading-relaxed font-medium whitespace-pre-wrap">{c.texto}</p>

            {/* Anexos em modo visualização */}
            {c.anexos && c.anexos.length > 0 && (
              <div className="pt-1 space-y-1.5">
                <div className="flex flex-wrap gap-2">
                  {c.anexos.map((anexo) => {
                    const isAudio = isAudioFile(anexo.nome_original)
                    const isImg = isImageFile(anexo.nome_original)
                    return (
                      <div
                        key={anexo.id}
                        className="flex flex-col gap-1 p-2 rounded-xl bg-white dark:bg-slate-800/90 border border-slate-200 dark:border-slate-700 shadow-2xs"
                      >
                        <div className="flex items-center gap-2">
                          {getCommentFileIcon(anexo.nome_original)}
                          <span
                            className="font-bold text-xs truncate max-w-[140px] sm:max-w-[200px] text-slate-900 dark:text-slate-100"
                            title={anexo.nome_original}
                          >
                            {anexo.nome_original}
                          </span>
                          <span className="text-[10px] text-slate-400 font-mono">
                            ({formatarTamanho(anexo.tamanho)})
                          </span>
                          <a
                            href={anexo.url}
                            target="_blank"
                            rel="noopener noreferrer"
                            download
                            className="p-1 text-slate-500 hover:text-indigo-600 dark:text-slate-400 dark:hover:text-indigo-300 rounded transition ml-auto"
                            title="Baixar anexo"
                          >
                            <Download className="w-3.5 h-3.5" />
                          </a>
                        </div>
                        {isAudio && (
                          <audio
                            controls
                            src={anexo.url}
                            preload="metadata"
                            className="w-full max-w-[260px] h-7 mt-0.5"
                          />
                        )}
                        {isImg && (
                          <a
                            href={anexo.url}
                            target="_blank"
                            rel="noopener noreferrer"
                            className="block max-w-[180px] max-h-28 overflow-hidden rounded-lg border border-slate-200 dark:border-slate-700 hover:opacity-90 transition mt-0.5"
                          >
                            <img
                              src={anexo.url}
                              alt={anexo.nome_original}
                              className="object-cover w-full h-full"
                              loading="lazy"
                            />
                          </a>
                        )}
                      </div>
                    )
                  })}
                </div>
              </div>
            )}
          </div>
        )}

        {/* Actions: Like + Reply */}
        {!isEditing && (
          <div className="flex items-center gap-3 pt-1">
            <button
              onClick={() => reagirMutation.mutate()}
              disabled={reagirMutation.isPending}
              className={`inline-flex items-center gap-1.5 text-[11px] font-bold px-2.5 py-1 rounded-lg border transition cursor-pointer disabled:opacity-60 ${
                c.user_reacted
                  ? 'bg-indigo-100 dark:bg-indigo-950/50 text-indigo-700 dark:text-indigo-300 border-indigo-300 dark:border-indigo-700'
                  : 'bg-slate-100 dark:bg-slate-800 text-slate-600 dark:text-slate-400 border-slate-200 dark:border-slate-700 hover:bg-indigo-50 dark:hover:bg-indigo-950/30 hover:text-indigo-600 hover:border-indigo-300'
              }`}
              title={c.user_reacted ? 'Remover like' : 'Curtir este comentário'}
            >
              <ThumbsUp className={`w-3 h-3 ${c.user_reacted ? 'fill-indigo-600 dark:fill-indigo-400' : ''}`} />
              <span>{(c.reacoes_count ?? 0) > 0 ? c.reacoes_count : 'Curtir'}</span>
            </button>
            {!isReply && (
              <button
                onClick={() => setReplyOpen(!replyOpen)}
                className={`inline-flex items-center gap-1.5 text-[11px] font-bold px-2.5 py-1 rounded-lg border transition cursor-pointer ${
                  replyOpen
                    ? 'bg-indigo-100 dark:bg-indigo-950/60 text-indigo-700 dark:text-indigo-300 border-indigo-300 dark:border-indigo-700'
                    : 'bg-slate-100 dark:bg-slate-800 text-slate-600 dark:text-slate-400 border-slate-200 dark:border-slate-700 hover:bg-slate-200 dark:hover:bg-slate-700'
                }`}
              >
                <CornerDownRight className="w-3 h-3" />
                <span>{replyOpen ? 'Cancelar' : 'Responder'}</span>
                {(c.respostas?.length ?? 0) > 0 && (
                  <span className="bg-indigo-600 text-white text-[9px] font-black px-1.5 py-0.5 rounded-full">
                    {c.respostas!.length}
                  </span>
                )}
              </button>
            )}
          </div>
        )}
      </div>

      {/* Replies (em ordem cronológica) */}
      {!isReply && (c.respostas?.length ?? 0) > 0 && (
        <div className="space-y-2 pt-0.5">
          {[...c.respostas!]
            .sort((a, b) => new Date(a.criado_em).getTime() - new Date(b.criado_em).getTime())
            .map((r) => (
              <CommentItem
                key={r.id}
                c={r}
                user={user}
                cicloAtual={cicloAtual}
                isReply
                onRefresh={onRefresh}
                commentsContainerRef={commentsContainerRef}
              />
            ))}
        </div>
      )}

      {/* Reply input (inline com foco automático e rolagem visível garantida) */}
      {replyOpen && !isReply && (
        <div
          ref={replyBoxRef}
          className="ml-6 space-y-2.5 p-3 rounded-2xl bg-slate-50/90 dark:bg-slate-800/90 border border-indigo-200/80 dark:border-indigo-800/60 shadow-xs"
        >
          {/* Header da resposta com identificação e botão cancelar */}
          <div className="flex items-center justify-between text-[11px] font-bold text-indigo-600 dark:text-indigo-400 pb-0.5">
            <span className="flex items-center gap-1.5">
              <CornerDownRight className="w-3.5 h-3.5" />
              <span>
                Respondendo a <strong className="font-extrabold text-slate-900 dark:text-slate-100">{c.autor_nome}</strong>
              </span>
            </span>
            <button
              type="button"
              onClick={() => {
                setReplyOpen(false)
                setReplyText('')
                setReplyArquivos([])
              }}
              className="text-slate-400 hover:text-rose-500 text-[10px] font-semibold flex items-center gap-1 cursor-pointer px-1.5 py-0.5 rounded-md hover:bg-rose-50 dark:hover:bg-rose-950/30 transition"
              title="Cancelar resposta (Esc)"
            >
              <X className="w-3 h-3" />
              <span>Cancelar</span>
            </button>
          </div>

          <div className="flex gap-2 items-center">
            <input
              ref={replyInputRef}
              type="text"
              value={replyText}
              onChange={(e) => setReplyText(e.target.value)}
              onKeyDown={(e) => {
                if (e.key === 'Escape') {
                  e.preventDefault()
                  setReplyOpen(false)
                  setReplyText('')
                  setReplyArquivos([])
                } else if (e.key === 'Enter' && !e.shiftKey && (replyText.trim() || replyArquivos.length > 0)) {
                  e.preventDefault()
                  responderMutation.mutate()
                }
              }}
              disabled={responderMutation.isPending}
              placeholder={`Responder a ${c.autor_nome}...`}
              className="flex-1 text-xs bg-white dark:bg-slate-900 border border-slate-300/80 dark:border-slate-700 rounded-xl px-3 py-2.5 focus:outline-none focus:ring-2 focus:ring-indigo-500 font-medium text-slate-800 dark:text-slate-100 disabled:opacity-60"
            />

            <input
              ref={replyFileInputRef}
              type="file"
              multiple
              className="hidden"
              onChange={handleReplyFiles}
            />
            <button
              type="button"
              disabled={responderMutation.isPending || replyArquivos.length >= MAX_ARQUIVOS_COMENTARIO}
              onClick={() => replyFileInputRef.current?.click()}
              className="p-2.5 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-900 text-slate-600 dark:text-slate-300 hover:text-indigo-600 dark:hover:text-indigo-400 hover:bg-slate-100 dark:hover:bg-slate-800 transition cursor-pointer disabled:opacity-40 shrink-0"
              title={`Anexar arquivo (até ${MAX_ARQUIVOS_COMENTARIO}, máx 25 MB cada)`}
            >
              <Paperclip className="w-4 h-4" />
            </button>

            <button
              disabled={(!replyText.trim() && replyArquivos.length === 0) || responderMutation.isPending}
              onClick={() => responderMutation.mutate()}
              className="inline-flex items-center justify-center bg-indigo-600 hover:bg-indigo-700 text-white p-2.5 rounded-xl disabled:opacity-50 disabled:cursor-wait transition cursor-pointer shadow-sm shrink-0"
              title="Publicar resposta"
            >
              {responderMutation.isPending ? <Loader2 className="w-3.5 h-3.5 animate-spin" /> : <Send className="w-3.5 h-3.5" />}
            </button>
          </div>

          {/* Prévia de anexos na resposta */}
          {replyArquivos.length > 0 && (
            <div className="flex flex-wrap gap-2 pt-1 border-t border-indigo-100 dark:border-indigo-900/50">
              {replyArquivos.map((file, idx) => (
                <div
                  key={idx}
                  className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-xl bg-white dark:bg-slate-900 border border-indigo-200 dark:border-indigo-800/60 text-indigo-950 dark:text-indigo-200 text-xs font-semibold"
                >
                  {getCommentFileIcon(file.name)}
                  <span className="truncate max-w-[120px]" title={file.name}>{file.name}</span>
                  <span className="text-[10px] text-indigo-600 dark:text-indigo-400 font-mono">
                    ({formatarTamanho(file.size)})
                  </span>
                  <button
                    type="button"
                    onClick={() => setReplyArquivos((prev) => prev.filter((_, i) => i !== idx))}
                    className="p-0.5 text-indigo-400 hover:text-rose-500 rounded transition cursor-pointer"
                    title="Remover anexo"
                  >
                    <X className="w-3 h-3" />
                  </button>
                </div>
              ))}
            </div>
          )}
        </div>
      )}
    </div>
  )
}

// ─── Props ─────────────────────────────────────────────────────────────────

