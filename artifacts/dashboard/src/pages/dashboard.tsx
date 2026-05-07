import { useState } from "react";
import { useBotData } from "@/hooks/use-bot-data";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent } from "@/components/ui/card";
import { Progress } from "@/components/ui/progress";
import { Button } from "@/components/ui/button";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table";
import { RefreshCw, Activity, AlertTriangle, TrendingUp, Crosshair, BarChart2, Wifi, Settings2, Check, Minus, Plus } from "lucide-react";
import { Skeleton } from "@/components/ui/skeleton";

export default function Dashboard() {
  const { stats, history, settings, loading, savingSettings, error, refetch, saveSettings } = useBotData();
  const [localScore, setLocalScore] = useState<number | null>(null);
  const [localModo, setLocalModo] = useState<string | null>(null);
  const [saved, setSaved] = useState(false);

  const scoreValue = localScore ?? settings.score_minimo;
  const modoValue = localModo ?? settings.modo;

  const isDirty = localScore !== null || localModo !== null;

  async function handleSave() {
    const ok = await saveSettings({
      score_minimo: scoreValue,
      modo: modoValue as "OTC" | "REGULAR" | "AMBOS",
    });
    if (ok) {
      setLocalScore(null);
      setLocalModo(null);
      setSaved(true);
      setTimeout(() => setSaved(false), 2000);
    }
  }

  if (error && !stats) {
    return (
      <div className="min-h-screen w-full flex flex-col items-center justify-center bg-background text-foreground">
        <AlertTriangle className="w-12 h-12 text-destructive mb-4" />
        <h2 className="text-xl font-bold mb-2">Erro de Conexão</h2>
        <p className="text-muted-foreground mb-6">{error.message}</p>
        <Button onClick={() => refetch()} variant="outline" className="border-primary text-primary hover:bg-primary/10">
          <RefreshCw className="mr-2 h-4 w-4" />
          Tentar Novamente
        </Button>
      </div>
    );
  }

  const isLoading = loading && !stats;

  return (
    <div className="min-h-screen bg-background text-foreground p-4 md:p-8 font-mono flex flex-col gap-6">
      {/* Header */}
      <header className="flex flex-col md:flex-row items-start md:items-center justify-between gap-4 border-b border-border pb-4">
        <div>
          <h1 className="text-2xl font-bold tracking-tighter flex items-center gap-2">
            <Activity className="text-primary w-6 h-6" />
            BOT DE SINAIS // TERMINAL
          </h1>
          <p className="text-sm text-muted-foreground uppercase tracking-widest mt-1">
            Operador de Opções Binárias
          </p>
        </div>

        <div className="flex items-center gap-3 flex-wrap justify-end">
          {isLoading ? (
            <Skeleton className="h-8 w-40" />
          ) : (
            <>
              <div className="flex flex-col items-end">
                <span className="text-xs text-muted-foreground">Último Scan</span>
                <span className="text-sm font-bold">
                  {stats?.ultimo_scan ? new Date(stats.ultimo_scan).toLocaleTimeString("pt-BR") : "N/A"}
                </span>
              </div>
              <div className="flex items-center gap-2 border border-border px-3 py-1.5 rounded bg-card">
                <Wifi className={`w-3.5 h-3.5 ${stats?.modo === "OTC" ? "text-yellow-400" : "text-blue-400"}`} />
                <span className="text-sm font-bold uppercase tracking-widest">
                  {stats?.modo === "OTC" ? "OTC" : stats?.modo === "AMBOS" ? "REG + OTC" : "REGULAR"}
                </span>
              </div>
              <div className="flex items-center gap-2 border border-border px-3 py-1.5 rounded bg-card">
                <div className={`w-3 h-3 rounded-full ${stats?.pausado ? "bg-destructive" : "bg-primary animate-pulse"}`} />
                <span className="text-sm font-bold uppercase">
                  {stats?.pausado ? "Pausado" : "Ativo"}
                </span>
              </div>
            </>
          )}
        </div>
      </header>

      {/* Settings Panel */}
      <Card className="bg-card border-border">
        <div className="p-4 border-b border-border flex items-center gap-2 bg-secondary/50">
          <Settings2 className="w-4 h-4 text-muted-foreground" />
          <h2 className="text-sm font-bold uppercase tracking-widest">Configurações do Bot</h2>
        </div>
        <CardContent className="p-5">
          <div className="flex flex-col md:flex-row gap-8 items-start md:items-center">

            {/* Score mínimo */}
            <div className="flex flex-col gap-2">
              <span className="text-xs text-muted-foreground uppercase tracking-widest">Score Mínimo</span>
              <div className="flex items-center gap-3">
                <button
                  onClick={() => setLocalScore(Math.max(1, scoreValue - 1))}
                  className="w-8 h-8 rounded border border-border bg-secondary flex items-center justify-center hover:bg-secondary/70 transition-colors"
                >
                  <Minus className="w-3.5 h-3.5" />
                </button>
                <div className="flex gap-0.5 items-center">
                  {Array.from({ length: 9 }).map((_, i) => (
                    <button
                      key={i}
                      onClick={() => setLocalScore(i + 1)}
                      className={`w-3 h-5 rounded-sm transition-all ${
                        i < scoreValue
                          ? "bg-primary"
                          : "bg-secondary hover:bg-secondary/70"
                      }`}
                    />
                  ))}
                </div>
                <button
                  onClick={() => setLocalScore(Math.min(9, scoreValue + 1))}
                  className="w-8 h-8 rounded border border-border bg-secondary flex items-center justify-center hover:bg-secondary/70 transition-colors"
                >
                  <Plus className="w-3.5 h-3.5" />
                </button>
                <span className="text-xl font-bold w-8 text-center">{scoreValue}</span>
                <span className="text-muted-foreground text-sm">/9</span>
              </div>
              <p className="text-xs text-muted-foreground">
                {scoreValue <= 3 ? "⚡ Muito permissivo — muitos sinais" :
                 scoreValue <= 5 ? "🔔 Permissivo — bastante sinais" :
                 scoreValue <= 6 ? "✅ Balanceado — recomendado" :
                 scoreValue <= 7 ? "🎯 Seletivo — sinais de qualidade" :
                 "🏆 Muito seletivo — apenas sinais fortes"}
              </p>
            </div>

            {/* Divisor vertical */}
            <div className="hidden md:block w-px h-16 bg-border" />

            {/* Modo de mercado */}
            <div className="flex flex-col gap-2">
              <span className="text-xs text-muted-foreground uppercase tracking-widest">Mercado</span>
              <div className="flex gap-2">
                {(["REGULAR", "OTC", "AMBOS"] as const).map((m) => (
                  <button
                    key={m}
                    onClick={() => setLocalModo(m)}
                    className={`px-4 py-2 rounded text-xs font-bold uppercase tracking-widest border transition-all ${
                      modoValue === m
                        ? m === "OTC"
                          ? "bg-yellow-400/20 border-yellow-500 text-yellow-400"
                          : m === "REGULAR"
                          ? "bg-blue-400/20 border-blue-500 text-blue-400"
                          : "bg-primary/20 border-primary text-primary"
                        : "bg-secondary/30 border-border text-muted-foreground hover:bg-secondary/60"
                    }`}
                  >
                    {m === "REGULAR" ? "🌐 Regular" : m === "OTC" ? "📌 OTC" : "⚡ Ambos"}
                  </button>
                ))}
              </div>
              <p className="text-xs text-muted-foreground">
                {modoValue === "OTC"
                  ? "Apenas pares OTC (sempre ativo, inclusive fim de semana)"
                  : modoValue === "REGULAR"
                  ? "Apenas mercado aberto (seg–sex)"
                  : "Regular + OTC — fim de semana apenas OTC automaticamente"}
              </p>
            </div>

            {/* Botão salvar */}
            <div className="flex flex-col items-start md:items-end md:ml-auto gap-1">
              <Button
                onClick={handleSave}
                disabled={!isDirty || savingSettings}
                className={`min-w-[120px] font-bold uppercase tracking-widest text-xs transition-all ${
                  saved
                    ? "bg-primary/20 text-primary border-primary"
                    : isDirty
                    ? "bg-primary text-primary-foreground"
                    : "opacity-40"
                }`}
                variant={saved ? "outline" : "default"}
              >
                {savingSettings ? (
                  <RefreshCw className="w-3.5 h-3.5 animate-spin mr-2" />
                ) : saved ? (
                  <Check className="w-3.5 h-3.5 mr-2" />
                ) : null}
                {saved ? "Salvo!" : savingSettings ? "Salvando..." : "Aplicar"}
              </Button>
              {isDirty && !savingSettings && (
                <button
                  onClick={() => { setLocalScore(null); setLocalModo(null); }}
                  className="text-xs text-muted-foreground hover:text-foreground transition-colors"
                >
                  Cancelar
                </button>
              )}
            </div>
          </div>
        </CardContent>
      </Card>

      {/* Stats Row */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <Card className="bg-card border-border">
          <CardContent className="p-6">
            <div className="flex items-center justify-between space-y-0 pb-2">
              <p className="text-sm font-medium text-muted-foreground uppercase">Sinais</p>
              <Activity className="h-4 w-4 text-muted-foreground" />
            </div>
            <div className="text-3xl font-bold">{isLoading ? <Skeleton className="h-8 w-20" /> : stats?.sinais || 0}</div>
          </CardContent>
        </Card>
        <Card className="bg-card border-border">
          <CardContent className="p-6">
            <div className="flex items-center justify-between space-y-0 pb-2">
              <p className="text-sm font-medium text-muted-foreground uppercase">Vitórias</p>
              <TrendingUp className="h-4 w-4 text-primary" />
            </div>
            <div className="text-3xl font-bold text-primary">{isLoading ? <Skeleton className="h-8 w-20" /> : stats?.vitorias || 0}</div>
          </CardContent>
        </Card>
        <Card className="bg-card border-border">
          <CardContent className="p-6">
            <div className="flex items-center justify-between space-y-0 pb-2">
              <p className="text-sm font-medium text-muted-foreground uppercase">Derrotas</p>
              <TrendingUp className="h-4 w-4 text-destructive rotate-180" />
            </div>
            <div className="text-3xl font-bold text-destructive">{isLoading ? <Skeleton className="h-8 w-20" /> : stats?.derrotas || 0}</div>
          </CardContent>
        </Card>
        <Card className="bg-card border-border">
          <CardContent className="p-6">
            <div className="flex items-center justify-between space-y-0 pb-2">
              <p className="text-sm font-medium text-muted-foreground uppercase">Taxa de Acerto</p>
              <Crosshair className="h-4 w-4 text-muted-foreground" />
            </div>
            {isLoading ? (
              <Skeleton className="h-8 w-20 mt-2" />
            ) : (
              <>
                <div className="text-3xl font-bold mb-2">{stats?.taxa || 0}%</div>
                <Progress value={stats?.taxa || 0} className="h-2 bg-secondary" />
              </>
            )}
          </CardContent>
        </Card>
      </div>

      {/* History Table */}
      <Card className="flex-1 bg-card border-border overflow-hidden flex flex-col">
        <div className="p-4 border-b border-border flex items-center justify-between bg-secondary/50">
          <h2 className="text-lg font-bold flex items-center gap-2">
            <BarChart2 className="w-5 h-5" />
            HISTÓRICO DE OPERAÇÕES
          </h2>
          {loading && !isLoading && <RefreshCw className="w-4 h-4 animate-spin text-muted-foreground" />}
        </div>
        <div className="overflow-auto flex-1">
          <Table>
            <TableHeader className="bg-card sticky top-0 z-10">
              <TableRow className="border-border hover:bg-transparent">
                <TableHead className="font-bold">PAR</TableHead>
                <TableHead className="font-bold">TIPO</TableHead>
                <TableHead className="font-bold">DIREÇÃO</TableHead>
                <TableHead className="font-bold">ENTRADA</TableHead>
                <TableHead className="font-bold">SCORE</TableHead>
                <TableHead className="font-bold">RSI</TableHead>
                <TableHead className="font-bold text-right">RESULTADO</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {isLoading ? (
                Array.from({ length: 5 }).map((_, i) => (
                  <TableRow key={i} className="border-border">
                    <TableCell><Skeleton className="h-4 w-16" /></TableCell>
                    <TableCell><Skeleton className="h-5 w-12 rounded" /></TableCell>
                    <TableCell><Skeleton className="h-6 w-16 rounded-full" /></TableCell>
                    <TableCell><Skeleton className="h-4 w-12" /></TableCell>
                    <TableCell><Skeleton className="h-4 w-20" /></TableCell>
                    <TableCell><Skeleton className="h-4 w-8" /></TableCell>
                    <TableCell className="text-right"><Skeleton className="h-6 w-20 ml-auto rounded-full" /></TableCell>
                  </TableRow>
                ))
              ) : history.length === 0 ? (
                <TableRow>
                  <TableCell colSpan={7} className="h-48 text-center text-muted-foreground uppercase tracking-widest">
                    Nenhum sinal registrado ainda.
                  </TableCell>
                </TableRow>
              ) : (
                history.map((item, idx) => (
                  <TableRow key={`${item.horario}-${idx}`} className="border-border hover:bg-secondary/20 transition-colors">
                    <TableCell className="font-bold">{item.par}</TableCell>
                    <TableCell>
                      <span className={`text-xs font-bold px-1.5 py-0.5 rounded tracking-widest border ${
                        item.otc
                          ? "border-yellow-500/50 text-yellow-400 bg-yellow-400/10"
                          : "border-blue-500/50 text-blue-400 bg-blue-400/10"
                      }`}>
                        {item.otc ? "OTC" : "REG"}
                      </span>
                    </TableCell>
                    <TableCell>
                      <Badge
                        variant="outline"
                        className={`font-bold ${item.direcao === "CALL" ? "text-primary border-primary bg-primary/10" : "text-destructive border-destructive bg-destructive/10"}`}
                      >
                        {item.direcao}
                      </Badge>
                    </TableCell>
                    <TableCell className="text-muted-foreground">{item.entrada}</TableCell>
                    <TableCell>
                      <div className="flex gap-0.5">
                        {Array.from({ length: 9 }).map((_, i) => (
                          <div
                            key={i}
                            className={`w-1.5 h-3 rounded-sm ${
                              i < item.score
                                ? item.direcao === "CALL" ? "bg-primary" : "bg-destructive"
                                : "bg-secondary"
                            }`}
                          />
                        ))}
                      </div>
                    </TableCell>
                    <TableCell className="text-muted-foreground">{item.rsi.toFixed(1)}</TableCell>
                    <TableCell className="text-right">
                      {!item.resultado ? (
                        <span className="text-muted-foreground uppercase text-xs tracking-wider animate-pulse">Aguardando</span>
                      ) : (
                        <Badge
                          variant="outline"
                          className={`uppercase tracking-wider ${
                            item.resultado === "ganhou"
                              ? "bg-primary/20 text-primary border-primary"
                              : "bg-destructive/20 text-destructive border-destructive"
                          }`}
                        >
                          {item.resultado}
                        </Badge>
                      )}
                    </TableCell>
                  </TableRow>
                ))
              )}
            </TableBody>
          </Table>
        </div>
      </Card>
    </div>
  );
}
