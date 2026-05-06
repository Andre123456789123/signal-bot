from datetime import datetime, timedelta
import pytz
from config import ANTI_LOSS_ATIVO, MAX_PERDAS_CONSECUTIVAS, PAUSA_APOS_PERDA_MINUTOS, FUSO_HORARIO


def agora_sp():
    return datetime.now(pytz.timezone(FUSO_HORARIO))


class GerenciadorDeRisco:
    def __init__(self):
        self.perdas_consecutivas = 0
        self.pausado_ate: datetime | None = None

    def esta_pausado_silencioso(self) -> bool:
        if not ANTI_LOSS_ATIVO:
            return False
        if self.pausado_ate and agora_sp() < self.pausado_ate:
            return True
        return False

    def esta_pausado(self) -> bool:
        if not ANTI_LOSS_ATIVO:
            return False
        agora = agora_sp()
        if self.pausado_ate and agora < self.pausado_ate:
            restante = int((self.pausado_ate - agora).total_seconds() / 60)
            print(f"[risco] Sinais pausados. Retomando em ~{restante} min.")
            return True
        if self.pausado_ate and agora >= self.pausado_ate:
            print("[risco] Pausa encerrada. Sinais retomados.")
            self.pausado_ate = None
            self.perdas_consecutivas = 0
        return False

    def registrar_perda(self):
        if not ANTI_LOSS_ATIVO:
            return
        self.perdas_consecutivas += 1
        print(f"[risco] Perdas consecutivas: {self.perdas_consecutivas}")
        if self.perdas_consecutivas >= MAX_PERDAS_CONSECUTIVAS:
            self.pausado_ate = agora_sp() + timedelta(minutes=PAUSA_APOS_PERDA_MINUTOS)
            print(f"[risco] Limite atingido. Pausando até {self.pausado_ate.strftime('%H:%M')} (Horário de Brasília)")

    def registrar_vitoria(self):
        self.perdas_consecutivas = 0
