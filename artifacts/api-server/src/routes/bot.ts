import { Router } from "express";
import { readFileSync, existsSync } from "fs";
import { join } from "path";

const router = Router();

const STATS_FILE = join(
  process.cwd(),
  "..",
  "..",
  "signal_bot",
  "shared",
  "stats.json",
);

function lerStats() {
  if (!existsSync(STATS_FILE)) {
    return {
      sinais: 0,
      vitorias: 0,
      derrotas: 0,
      taxa: 0,
      pausado: false,
      ultimo_scan: null,
      historico: [],
    };
  }
  try {
    return JSON.parse(readFileSync(STATS_FILE, "utf-8"));
  } catch {
    return null;
  }
}

router.get("/bot/stats", (req, res) => {
  const stats = lerStats();
  if (!stats) {
    res.status(500).json({ error: "Erro ao ler dados do bot" });
    return;
  }
  res.json(stats);
});

router.get("/bot/historico", (req, res) => {
  const stats = lerStats();
  if (!stats) {
    res.status(500).json({ error: "Erro ao ler histórico" });
    return;
  }
  const historico = [...(stats.historico || [])].reverse().slice(0, 30);
  res.json({ historico });
});

export default router;
