#!/bin/sh
set -e

echo "==> [SHM Scheduler] Inicializando serviço periódico dedicado..."

if [ -n "$POSTGRES_HOST" ]; then
    echo "==> [SHM Scheduler] Aguardando PostgreSQL em $POSTGRES_HOST:${POSTGRES_PORT:-5432}..."
    while ! nc -z "$POSTGRES_HOST" "${POSTGRES_PORT:-5432}" 2>/dev/null; do
        sleep 1
    done
    echo "==> [SHM Scheduler] PostgreSQL conectado!"
fi

exec python -u - <<'PY'
import os
import subprocess
import sys
import time
from datetime import datetime
from zoneinfo import ZoneInfo

TZ = ZoneInfo(os.environ.get("TIME_ZONE", "America/Sao_Paulo"))


def run_cmd(name: str, args: list[str]) -> None:
    ts = datetime.now(TZ).strftime("%Y-%m-%d %H:%M:%S %Z")
    print(f"[SCHEDULER {ts}] Iniciando {name}...", flush=True)
    result = subprocess.run([sys.executable, "manage.py", *args], check=False)
    print(f"[SCHEDULER] {name} finalizado com exit={result.returncode}", flush=True)


print("[SCHEDULER] Loop periódico ativo (lembretes 5m | sync Drive 15m | expiração 08:00 | extratos dia 1 09:00).", flush=True)

last_minute_key = None
while True:
    now = datetime.now(TZ)
    minute_key = now.strftime("%Y-%m-%d %H:%M")

    if minute_key != last_minute_key:
        last_minute_key = minute_key

        # 1. Lembretes de agendamento: a cada 5 minutos
        if now.minute % 5 == 0:
            run_cmd("processar_lembretes_schedule", ["processar_lembretes_schedule"])

        # 2. Recuperação e sincronização Storage Drive: a cada 15 minutos
        if now.minute % 15 == 0:
            run_cmd("sincronizar_storage_drive", ["sincronizar_storage_drive", "--apenas-erros", "--stale-minutes", "30"])

        # 3. Verificação diária de expiração de contratos: todos os dias às 08:00
        if now.hour == 8 and now.minute == 0:
            run_cmd("verificar_expiracao_contratos", ["verificar_expiracao_contratos"])

        # 4. Envio mensal de extratos PDF: dia 1 de cada mês às 09:00
        if now.day == 1 and now.hour == 9 and now.minute == 0:
            run_cmd("enviar_extratos_mensais", ["enviar_extratos_mensais"])

    # Dorme até a virada do próximo minuto
    sleep_seconds = max(1, 60 - datetime.now(TZ).second)
    time.sleep(sleep_seconds)
PY
