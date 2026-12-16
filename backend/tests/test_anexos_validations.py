import pytest
from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from apps.core.validators import (
    validar_arquivo_anexo,
    extrair_extensao,
    TAMANHO_MAXIMO_ANEXO_BYTES,
)


def test_extrair_extensao():
    assert extrair_extensao("documento.pdf") == "pdf"
    assert extrair_extensao("GRAVACAO.MP3") == "mp3"
    assert extrair_extensao("arquivo.tar.gz") == "gz"
    assert extrair_extensao("sem_extensao") == ""
    assert extrair_extensao("") == ""


def test_validar_arquivo_valido_mp3():
    audio = SimpleUploadedFile("audio_chamado.mp3", b"ID3 fake audio content", content_type="audio/mpeg")
    # Não deve lançar exceção
    validar_arquivo_anexo(audio)


def test_validar_arquivo_valido_pdf():
    pdf = SimpleUploadedFile("briefing.pdf", b"%PDF-1.4 fake content", content_type="application/pdf")
    validar_arquivo_anexo(pdf)


def test_validar_arquivo_valido_imagem_png():
    img = SimpleUploadedFile("print_erro.png", b"\x89PNG fake png content", content_type="image/png")
    validar_arquivo_anexo(img)


def test_validar_arquivo_tamanho_excedido_25mb():
    tamanho_acima = TAMANHO_MAXIMO_ANEXO_BYTES + 1024
    # Criamos um mock ou arquivo com size simulado
    arquivo_pesado = SimpleUploadedFile("pesado.pdf", b"x" * 100, content_type="application/pdf")
    arquivo_pesado.size = tamanho_acima

    with pytest.raises(ValidationError) as excinfo:
        validar_arquivo_anexo(arquivo_pesado)
    assert "excedendo o limite máximo permitido de 25 MB" in str(excinfo.value)


def test_validar_arquivo_extensao_proibida_exe():
    malicioso = SimpleUploadedFile("setup.exe", b"MZ fake binary", content_type="application/x-msdownload")
    with pytest.raises(ValidationError) as excinfo:
        validar_arquivo_anexo(malicioso)
    assert "estritamente proibido por motivos de segurança" in str(excinfo.value)


def test_validar_arquivo_extensao_proibida_script():
    script = SimpleUploadedFile("deploy.sh", b"#!/bin/bash echo oi", content_type="text/x-shellscript")
    with pytest.raises(ValidationError) as excinfo:
        validar_arquivo_anexo(script)
    assert "estritamente proibido por motivos de segurança" in str(excinfo.value)


def test_validar_arquivo_extensao_desconhecida():
    desconhecido = SimpleUploadedFile("disco.iso", b"fake iso", content_type="application/octet-stream")
    with pytest.raises(ValidationError) as excinfo:
        validar_arquivo_anexo(desconhecido)
    assert "não é permitida" in str(excinfo.value)


def test_p18_calcular_hash_sha256_unificado():
    """P18.2: calcular_hash_sha256 unificada em apps.core.utils e re-exportada em storage.paths."""
    from apps.core.utils import calcular_hash_sha256 as hash_utils
    from apps.core.storage.paths import calcular_hash_sha256 as hash_paths

    assert hash_paths is hash_utils
    assert len(hash_paths(b"conteudo-teste")) == 64


def test_p18_svg_bloqueado_em_anexos_e_xss_bloqueado_em_branding():
    """P18.3: .svg removido de anexos comuns; .svg com XSS bloqueado em branding."""
    from apps.core.validators import validar_imagem_branding

    svg_anexo = SimpleUploadedFile("icone.svg", b"<svg><circle r='5'/></svg>", content_type="image/svg+xml")
    with pytest.raises(ValidationError):
        validar_arquivo_anexo(svg_anexo)

    svg_xss = SimpleUploadedFile(
        "logo.svg",
        b"<svg xmlns='http://www.w3.org/2000/svg'><script>alert(1)</script></svg>",
        content_type="image/svg+xml",
    )
    with pytest.raises(ValidationError):
        validar_imagem_branding(svg_xss)

    svg_onload = SimpleUploadedFile(
        "logo.svg",
        b"<svg onload='alert(1)'></svg>",
        content_type="image/svg+xml",
    )
    with pytest.raises(ValidationError):
        validar_imagem_branding(svg_onload)


def test_p18_magic_bytes_bloqueia_executavel_e_spoofing():
    """P18.3: magic bytes bloqueia MZ disfarçado de PDF e texto disfarçado de PNG."""
    exe_disfarcado = SimpleUploadedFile("falso.pdf", b"MZ\x90\x00\x03\x00", content_type="application/pdf")
    with pytest.raises(ValidationError):
        validar_arquivo_anexo(exe_disfarcado)

    png_falso = SimpleUploadedFile("falso.png", b"nao-sou-um-png-real", content_type="image/png")
    with pytest.raises(ValidationError):
        validar_arquivo_anexo(png_falso)


@pytest.mark.django_db
def test_p18_backfill_sincronizar_storage_inclui_extrato_e_contrato_documento():
    """P18.2: sincronizar_storage_drive faz backfill de ExtratoOficialGerado e ContratoDocumento."""
    from decimal import Decimal
    from django.core.management import call_command
    from django.utils import timezone
    from apps.accounts.models import User, UserRole
    from apps.clientes.models import Cliente
    from apps.contratos.models import Contrato, ContratoDocumento, ExtratoOficialGerado, StatusContrato
    from apps.core.models import RegistroSincronizacaoDrive

    admin = User.objects.create_superuser(username="admin_p18", email="admin_p18@shm.com", password="123", role=UserRole.EMPRESA_ADMIN)
    cliente = Cliente.objects.create(razao_social="Cliente P18", cnpj="33444555000188")
    contrato = Contrato.objects.create(
        numero="CT-2026-P18",
        cliente=cliente,
        data_inicio=timezone.localdate(),
        horas_contratadas=Decimal("10.00"),
        saldo=Decimal("10.00"),
        status=StatusContrato.ATIVO,
        criado_por=admin,
    )
    doc = ContratoDocumento.objects.create(
        contrato=contrato,
        arquivo=SimpleUploadedFile("contrato_p18.pdf", b"%PDF-1.4 doc p18", content_type="application/pdf"),
        nome_original="contrato_p18.pdf",
        tamanho_bytes=16,
        hash_sha256="a" * 64,
        enviado_por=admin,
    )
    extrato = ExtratoOficialGerado.objects.create(
        contrato=contrato,
        arquivo=SimpleUploadedFile("extrato_p18.pdf", b"%PDF-1.4 ext p18", content_type="application/pdf"),
        periodo_referencia="2026-12",
        hash_sha256="b" * 64,
        horas_contratadas=Decimal("10.00"),
        horas_consumidas=Decimal("0.00"),
        saldo_disponivel=Decimal("10.00"),
    )

    call_command("sincronizar_storage_drive", cliente_id=cliente.id)

    assert RegistroSincronizacaoDrive.objects.filter(
        origem_modelo="contratos.ContratoDocumento", origem_id=str(doc.id)
    ).exists()
    assert RegistroSincronizacaoDrive.objects.filter(
        origem_modelo="contratos.ExtratoOficialGerado", origem_id=str(extrato.id)
    ).exists()
