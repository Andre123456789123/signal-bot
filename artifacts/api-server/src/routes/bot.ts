import { Router } from "express";
import { readFileSync, existsSync, writeFileSync, mkdirSync } from "fs";
import { join, dirname } from "path";

const router = Router();

const SHARED_DIR = join(process.cwd(), "..", "..", "signal_bot", "shared");
const STATS_FILE = join(SHARED_DIR, "stats.json");
const SETTINGS_FILE = join(SHARED_DIR, "settings.json");

const DEFAULT_SETTINGS = { score_minimo: 6, modo: "AMBOS" };
const VALID_MODOS = ["OTC", "REGULAR", "AMBOS"];

function lerStats() {
  if (!existsSync(STATS_FILE)) {
    return { sinais: 0, vitorias: 0, derrotas: 0, taxa: 0, pausado: false, ultimo_scan: null, historico: [] };
  }
  try {
    return JSON.parse(readFileSync(STATS_FILE, "utf-8"));
  } catch {
    return null;
  }
}

function lerSettings() {
  if (!existsSync(SETTINGS_FILE)) return DEFAULT_SETTINGS;
  try {
    return { ...DEFAULT_SETTINGS, ...JSON.parse(readFileSync(SETTINGS_FILE, "utf-8")) };
  } catch {
    return DEFAULT_SETTINGS;
  }
}

router.get("/healthz", (_req, res) => {
  res.json({ ok: true, ts: new Date().toISOString() });
});

router.get("/bot/stats", (req, res) => {
  const stats = lerStats();
  if (!stats) { res.status(500).json({ error: "Erro ao ler dados do bot" }); return; }
  res.json(stats);
});

router.get("/bot/historico", (req, res) => {
  const stats = lerStats();
  if (!stats) { res.status(500).json({ error: "Erro ao ler histórico" }); return; }
  const historico = [...(stats.historico || [])].reverse().slice(0, 30);
  res.json({ historico });
});

router.get("/bot/settings", (req, res) => {
  res.json(lerSettings());
});

router.post("/bot/settings", (req, res) => {
  const { score_minimo, modo } = req.body as { score_minimo?: number; modo?: string };
  const current = lerSettings();

  if (score_minimo !== undefined) {
    const val = Number(score_minimo);
    if (!Number.isInteger(val) || val < 1 || val > 9) {
      res.status(400).json({ error: "score_minimo deve ser um inteiro entre 1 e 9" });
      return;
    }
    current.score_minimo = val;
  }

  if (modo !== undefined) {
    if (!VALID_MODOS.includes(modo)) {
      res.status(400).json({ error: `modo deve ser um de: ${VALID_MODOS.join(", ")}` });
      return;
    }
    current.modo = modo;
  }

  try {
    mkdirSync(dirname(SETTINGS_FILE), { recursive: true });
    writeFileSync(SETTINGS_FILE, JSON.stringify(current, null, 2));
    res.json(current);
  } catch {
    res.status(500).json({ error: "Erro ao salvar configurações" });
  }
});

export default router;
