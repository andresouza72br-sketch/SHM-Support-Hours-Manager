export const MAX_TAMANHO_ANEXO_BYTES = 25 * 1024 * 1024 // 25 MB

// Em paridade exata com backend/apps/core/validators.py (P18.3 + P19.2)
export const EXTENSOES_PERMITIDAS = new Set([
  'pdf', 'docx', 'doc', 'xlsx', 'xls', 'csv', 'txt', 'odt', 'ods', 'rtf',
  'png', 'jpg', 'jpeg', 'webp', 'gif',
  'mp3', 'wav', 'ogg', 'm4a',
  'zip', 'rar', '7z', 'tar', 'gz',
])

// 14 extensões executáveis/perigosas estritamente bloqueadas em paridade com o backend
export const EXTENSOES_PROIBIDAS = new Set([
  'exe', 'bat', 'cmd', 'sh', 'bin', 'com', 'scr', 'vbs', 'js', 'msi', 'jar', 'apk', 'app', 'pif',
])

export function extrairExtensao(nomeArquivo: string): string {
  if (!nomeArquivo || !nomeArquivo.includes('.')) return ''
  return nomeArquivo.split('.').pop()?.toLowerCase() || ''
}

export function validarArquivoAnexo(file: { name: string; size: number }): string | null {
  const ext = extrairExtensao(file.name)
  if (EXTENSOES_PROIBIDAS.has(ext)) {
    return `O arquivo "${file.name}" possui formato executável (.${ext}) proibido por segurança.`
  }
  if (!EXTENSOES_PERMITIDAS.has(ext)) {
    return `O arquivo "${file.name}" possui extensão (.${ext}) não permitida.`
  }
  if (file.size > MAX_TAMANHO_ANEXO_BYTES) {
    return `O arquivo "${file.name}" excede o limite máximo de 25 MB.`
  }
  return null
}
