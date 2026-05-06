import { useState, useEffect, useCallback } from "react";

export interface HistoricoItem {
  par: string;
  direcao: "CALL" | "PUT";
  score: number;
  rsi: number;
  entrada: string;
  horario: string;
  resultado: null | "ganhou" | "perdeu";
}

export interface BotStats {
  sinais: number;
  vitorias: number;
  derrotas: number;
  taxa: number;
  pausado: boolean;
  ultimo_scan: string;
  historico?: HistoricoItem[];
}

export function useBotData() {
  const [stats, setStats] = useState<BotStats | null>(null);
  const [history, setHistory] = useState<HistoricoItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<Error | null>(null);

  const fetchData = useCallback(async () => {
    try {
      const [statsRes, histRes] = await Promise.all([
        fetch("/api/bot/stats"),
        fetch("/api/bot/historico"),
      ]);

      if (!statsRes.ok || !histRes.ok) {
        throw new Error("Falha ao buscar dados do bot");
      }

      const statsData = await statsRes.json();
      const histData = await histRes.json();

      setStats(statsData);
      setHistory(histData.historico || []);
      setError(null);
    } catch (err) {
      setError(err instanceof Error ? err : new Error("Erro desconhecido"));
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchData();
    const interval = setInterval(fetchData, 20000);
    return () => clearInterval(interval);
  }, [fetchData]);

  return { stats, history, loading, error, refetch: fetchData };
}
