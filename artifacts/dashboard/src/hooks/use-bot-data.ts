import { useState, useEffect, useCallback } from "react";

export interface HistoricoItem {
  par: string;
  direcao: "CALL" | "PUT";
  score: number;
  rsi: number;
  entrada: string;
  horario: string;
  resultado: null | "ganhou" | "perdeu";
  otc: boolean;
}

export interface BotStats {
  sinais: number;
  vitorias: number;
  derrotas: number;
  taxa: number;
  pausado: boolean;
  ultimo_scan: string;
  modo: string;
  historico?: HistoricoItem[];
}

export interface BotSettings {
  score_minimo: number;
  modo: "OTC" | "REGULAR" | "AMBOS";
}

export function useBotData() {
  const [stats, setStats] = useState<BotStats | null>(null);
  const [history, setHistory] = useState<HistoricoItem[]>([]);
  const [settings, setSettings] = useState<BotSettings>({ score_minimo: 6, modo: "AMBOS" });
  const [loading, setLoading] = useState(true);
  const [savingSettings, setSavingSettings] = useState(false);
  const [error, setError] = useState<Error | null>(null);

  const fetchData = useCallback(async () => {
    try {
      const [statsRes, histRes, settingsRes] = await Promise.all([
        fetch("/api/bot/stats"),
        fetch("/api/bot/historico"),
        fetch("/api/bot/settings"),
      ]);

      if (!statsRes.ok || !histRes.ok) throw new Error("Falha ao buscar dados do bot");

      const statsData = await statsRes.json();
      const histData = await histRes.json();
      const settingsData = settingsRes.ok ? await settingsRes.json() : null;

      setStats(statsData);
      setHistory(histData.historico || []);
      if (settingsData) setSettings(settingsData);
      setError(null);
    } catch (err) {
      setError(err instanceof Error ? err : new Error("Erro desconhecido"));
    } finally {
      setLoading(false);
    }
  }, []);

  const saveSettings = useCallback(async (newSettings: Partial<BotSettings>) => {
    setSavingSettings(true);
    try {
      const res = await fetch("/api/bot/settings", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(newSettings),
      });
      if (!res.ok) throw new Error("Falha ao salvar configurações");
      const saved = await res.json();
      setSettings(saved);
      return true;
    } catch {
      return false;
    } finally {
      setSavingSettings(false);
    }
  }, []);

  useEffect(() => {
    fetchData();
    const interval = setInterval(fetchData, 20000);
    return () => clearInterval(interval);
  }, [fetchData]);

  return { stats, history, settings, loading, savingSettings, error, refetch: fetchData, saveSettings };
}
