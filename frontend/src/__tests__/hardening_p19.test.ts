import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import { resolve } from 'node:path'
import test from 'node:test'

import {
  EXTENSOES_PERMITIDAS,
  EXTENSOES_PROIBIDAS,
  MAX_TAMANHO_ANEXO_BYTES,
  validarArquivoAnexo,
} from '../utils/fileValidation.ts'

test('P19.2: EXTENSOES_PROIBIDAS possui 14 itens incluindo app e pif em paridade com o backend', () => {
  assert.equal(EXTENSOES_PROIBIDAS.size, 14)
  for (const ext of ['exe', 'bat', 'cmd', 'sh', 'bin', 'com', 'scr', 'vbs', 'js', 'msi', 'jar', 'apk', 'app', 'pif']) {
    assert.equal(EXTENSOES_PROIBIDAS.has(ext), true, `Extensão proibida ausente: ${ext}`)
  }
  assert.equal(EXTENSOES_PERMITIDAS.has('svg'), false, 'SVG não deve estar na whitelist de anexos gerais')
})

test('P19.2: validarArquivoAnexo bloqueia .app, .pif, .svg e arquivos > 25MB e aceita .pdf', () => {
  assert.match(validarArquivoAnexo({ name: 'instalador.app', size: 1024 }) || '', /proibido/i)
  assert.match(validarArquivoAnexo({ name: 'atalho.pif', size: 1024 }) || '', /proibido/i)
  assert.match(validarArquivoAnexo({ name: 'vetor.svg', size: 1024 }) || '', /não permitida/i)
  assert.match(
    validarArquivoAnexo({ name: 'grande.pdf', size: MAX_TAMANHO_ANEXO_BYTES + 1 }) || '',
    /25 MB/i
  )
  assert.equal(validarArquivoAnexo({ name: 'relatorio.pdf', size: 2048 }), null)
})

test('P19.2: ThemeContext não grava localStorage no efeito de montagem automática', () => {
  const themeSrc = readFileSync(resolve(import.meta.dirname, '../contexts/ThemeContext.tsx'), 'utf-8')
  assert.match(themeSrc, /persistExplicitTheme/)
  // O useEffect que aplica classes no DOM não deve chamar localStorage.setItem diretamente
  const firstEffect = themeSrc.split('useEffect(() => {')[1]?.split('}, [theme])')[0] || ''
  assert.equal(firstEffect.includes('localStorage.setItem'), false)
})

test('P19.2: App.tsx protege rotas /admin/* com EmpresaRoute e AuthContext limpa sessão no AUTH_EXPIRED_EVENT', () => {
  const appSrc = readFileSync(resolve(import.meta.dirname, '../App.tsx'), 'utf-8')
  assert.match(appSrc, /path="\/admin\/dashboard"\s+element=\{<EmpresaRoute>/)
  assert.match(appSrc, /path="\/admin\/pedidos\/:id\/analise"\s+element=\{<EmpresaRoute>/)
  assert.match(appSrc, /path="\/admin\/ciclos\/:id\/execucao"\s+element=\{<EmpresaRoute>/)

  const clientSrc = readFileSync(resolve(import.meta.dirname, '../api/client.ts'), 'utf-8')
  const authSrc = readFileSync(resolve(import.meta.dirname, '../contexts/AuthContext.tsx'), 'utf-8')
  assert.match(clientSrc, /export const AUTH_EXPIRED_EVENT = 'shm:auth-expired'/)
  assert.match(authSrc, /window\.addEventListener\(AUTH_EXPIRED_EVENT/)
})

test('GAP-X02: App.tsx usa React.lazy e Suspense para rotas secundárias e CicloCarousel foi modularizado', () => {
  const appSrc = readFileSync(resolve(import.meta.dirname, '../App.tsx'), 'utf-8')
  assert.match(appSrc, /lazy\(\s*\(\)\s*=>\s*import\(/)
  assert.match(appSrc, /<Suspense\s+fallback=/)

  const carouselSrc = readFileSync(resolve(import.meta.dirname, '../components/ciclos/CicloCarousel.tsx'), 'utf-8')
  assert.match(carouselSrc, /from '\.\/carousel\/CommentSection'/)
  assert.ok(carouselSrc.split('\n').length < 1200, 'CicloCarousel.tsx deve ter menos de 1200 linhas após extração')
})
