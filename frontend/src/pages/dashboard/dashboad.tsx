
import { useState, useEffect } from "react";
import {
  MdLocationOn,
  MdSearch,
  MdStore,
  MdGroups,
  MdAttachMoney,
  MdTrendingUp,
  MdCheckCircle,
  MdLogout,
  MdBarChart,
  MdNotifications,
  MdBusiness,
  MdMap,
  MdError,
  MdHourglassEmpty,
  MdInfo,
  MdHistory,
  MdPlace,
} from "react-icons/md";
import { useNavigate } from "react-router-dom";

interface CidadePib {
  nome_municipio: string;
  pib_medio: number;
}

function parseLogradouroCsv(text: string): string[] {
  const lines = text.trim().split("\n").slice(1); // skip header
  return lines
    .map((line) => {
      // format: index,index2,tipo_logradouro
      const parts = line.split(",");
      if (parts.length < 3) return "";
      return parts.slice(2).join(",").trim();
    })
    .filter((v) => v.length > 0);
}

function parseCidadePibCsv(text: string): CidadePib[] {
  const lines = text.trim().split("\n").slice(1); // skip header
  return lines
    .map((line) => {
      // format: index,nome_municipio,pib_medio
      const parts = line.split(",");
      if (parts.length < 3) return null;
      const nome = parts[1]?.trim();
      const pib = parseFloat(parts[2]);
      if (!nome || isNaN(pib)) return null;
      return { nome_municipio: nome, pib_medio: pib };
    })
    .filter((v): v is CidadePib => v !== null);
}

function parseRamoAtividadeCsv(text: string): string[] {
  const lines = text.trim().split("\n").slice(1); // skip header
  return lines
    .map((line) => {
      // format: index,index2,"ramo_atividade" (may be quoted)
      const firstComma = line.indexOf(",");
      const secondComma = line.indexOf(",", firstComma + 1);
      if (secondComma === -1) return "";
      return line.slice(secondComma + 1).replace(/^"|"$/g, "").trim();
    })
    .filter((v) => v.length > 0);
}

function parseCidadeBairrosCsv(text: string): Map<string, string[]> {
  const lines = text.trim().split("\n").slice(1); // skip header
  const map = new Map<string, string[]>();
  for (const line of lines) {
    const firstComma = line.indexOf(",");
    if (firstComma === -1) continue;
    const municipio = line.slice(0, firstComma).trim();
    const bairro = line.slice(firstComma + 1).trim();
    if (!municipio || !bairro) continue;
    const arr = map.get(municipio);
    if (arr) {
      arr.push(bairro);
    } else {
      map.set(municipio, [bairro]);
    }
  }
  return map;
}

export default function Dashboard() {
  const navigate = useNavigate();

  // Lookup data
  const [cidades, setCidades] = useState<CidadePib[]>([]);
  const [ramos, setRamos] = useState<string[]>([]);
  const [logradouros, setLogradouros] = useState<string[]>([]);
  const [bairrosLookup, setBairrosLookup] = useState<Map<string, string[]>>(new Map());

  // Form fields
  const [ramoAtividade, setRamoAtividade] = useState("");
  const [nomeMunicipio, setNomeMunicipio] = useState("");
  const [capitalSocial, setCapitalSocial] = useState("");
  const [porteEmpresa, setPorteEmpresa] = useState("");
  const [bairro, setBairro] = useState("");
  const [tipoLogradouro, setTipoLogradouro] = useState("");

  // Derived
  const [pibMedio, setPibMedio] = useState<number | null>(null);
  const [bairrosFiltrados, setBairrosFiltrados] = useState<string[]>([]);

  // Prediction state
  const [prediction, setPrediction] = useState<{
    prediction: number;
    confidence: number | null;
    prediction_probability: number | null;
    adjusted_probability: number | null;
    historical_sample_count: number;
    historical_success_rate: number | null;
    evidence_level: string | null;
  } | null>(null);
  const [loading, setLoading] = useState(false);
  const [formError, setFormError] = useState<string | null>(null);

  // Load CSVs on mount
  useEffect(() => {
    fetch("/data/cidade-pib.csv")
      .then((r) => r.text())
      .then((text) => setCidades(parseCidadePibCsv(text)))
      .catch((err) => console.error("Erro ao carregar cidade-pib.csv:", err));

    fetch("/data/ramo-atividade.csv")
      .then((r) => r.text())
      .then((text) => {
        const sorted = parseRamoAtividadeCsv(text).sort((a, b) =>
          a.localeCompare(b, "pt-BR")
        );
        setRamos(sorted);
      })
      .catch((err) => console.error("Erro ao carregar ramo-atividade.csv:", err));

    fetch("/data/logradouro.csv")
      .then((r) => r.text())
      .then((text) => setLogradouros(parseLogradouroCsv(text)))
      .catch((err) => console.error("Erro ao carregar logradouro.csv:", err));
    fetch("/data/cidade-bairros-revisado.csv")
      .then((r) => r.text())
      .then((text) => setBairrosLookup(parseCidadeBairrosCsv(text)))
      .catch((err) => console.error("Erro ao carregar cidade-bairros-revisado.csv:", err));
  }, []);

  // Derive pib_medio and filtered bairros when municipality changes
  useEffect(() => {
    if (!nomeMunicipio) {
      setPibMedio(null);
      setBairrosFiltrados([]);
      setBairro("");
      return;
    }
    const cidade = cidades.find((c) => c.nome_municipio === nomeMunicipio);
    setPibMedio(cidade?.pib_medio ?? null);
    setBairrosFiltrados(bairrosLookup.get(nomeMunicipio) ?? []);
    setBairro("");
  }, [nomeMunicipio, cidades, bairrosLookup]);

  function handleLogout() {
    localStorage.removeItem("semearAuthenticatedUser");
    navigate("/login");
  }

  async function handleSubmit() {
    setFormError(null);
    setPrediction(null);

    if (!ramoAtividade || !nomeMunicipio || !capitalSocial || !porteEmpresa || !tipoLogradouro || !bairro || pibMedio === null) {
      setFormError("Preencha todos os campos antes de continuar.");
      return;
    }

    setLoading(true);
    try {
      const API_URL = import.meta.env.VITE_API_URL || "http://localhost:8000";
      const res = await fetch(`${API_URL}/predict`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          ramo_atividade: ramoAtividade,
          nome_municipio: nomeMunicipio,
          capital_social: parseFloat(capitalSocial),
          porte_empresa: porteEmpresa,
          tipo_logradouro: tipoLogradouro,
          pib_medio: pibMedio,
          bairro: bairro,
        }),
      });

      if (!res.ok) {
        const err = await res.json().catch(() => null);
        const detail = err?.detail;
        if (Array.isArray(detail)) {
          setFormError(detail.map((e: { message: string }) => e.message).join(" "));
        } else {
          setFormError("Erro ao processar a previsão. Tente novamente.");
        }
        return;
      }

      const data = await res.json();
      setPrediction(data);
    } catch {
      setFormError("Não foi possível conectar ao servidor.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="min-h-screen bg-slate-50 text-slate-900">
      <aside className="fixed left-0 top-0 z-20 flex h-full w-64 flex-col bg-green-950 px-6 py-8 text-white">
        <div>
          <h1 className="text-2xl font-black">SEMEAR</h1>
          <p className="mt-2 text-xs tracking-[0.25em] text-green-300">
            INTELIGÊNCIA DIGITAL
          </p>
        </div>

        <nav className="mt-12 space-y-3">
          <button className="flex w-full items-center gap-3 rounded-xl bg-green-800 px-4 py-3 text-left font-semibold text-white">
            <MdBarChart className="text-xl" />
            Análise
          </button>
        </nav>

        <div className="mt-auto space-y-3 border-t border-green-800 pt-6">
        
          <button
            onClick={handleLogout}
            className="flex w-full items-center gap-3 rounded-xl px-4 py-3 text-left font-medium text-red-300 transition hover:bg-red-950/40"
          >
            <MdLogout className="text-xl" />
            Sair
          </button>
        </div>
      </aside>

      <main className="ml-64 min-h-screen">
        <header className="sticky top-0 z-10 flex h-[88px] items-center justify-between border-b border-slate-200 bg-white/95 px-8 backdrop-blur">
          <div>
            <h2 className="text-xl font-black">Olá, Semear!</h2>
            <p className="text-sm text-slate-500">
              Analise regiões, concorrência e potencial comercial antes de abrir
              seu negócio.
            </p>
          </div>

          <div className="flex items-center gap-6">
            <button className="rounded-full p-2 text-slate-500 transition hover:bg-slate-100">
              <MdNotifications className="text-xl" />
            </button>

            <div className="h-10 w-px bg-slate-200" />

            <div className="flex h-11 w-11 items-center justify-center rounded-full bg-green-700 font-bold text-white">
              S
            </div>
          </div>
        </header>

        <section className="px-8 py-8">
          <div className="mx-auto max-w-7xl">
            <section className="grid gap-8 lg:grid-cols-[0.9fr_1.1fr] items-stretch">
              <div className="rounded-3xl bg-white p-8 shadow-sm">
                <span className="rounded-full bg-green-100 px-4 py-2 text-xs font-bold uppercase text-green-700">
                  Nova consulta
                </span>

                <h2 className="mt-5 text-4xl font-black leading-tight">
                  Análise de Ponto Comercial
                </h2>

                <p className="mt-3 text-slate-500">
                  Informe os dados do seu negócio para descobrir o potencial da
                  região.
                </p>

                <div className="mt-6 space-y-4">
                  {/* Ramo de Atividade */}
                  <div>
                    <label className="text-sm font-bold text-slate-600">
                      Ramo de atividade
                    </label>
                    <div className="mt-1.5 flex h-12 items-center gap-3 rounded-2xl border border-slate-200 bg-slate-50 px-4">
                      <MdStore className="text-xl text-green-700 shrink-0" />
                      <select
                        className="w-full bg-transparent outline-none"
                        value={ramoAtividade}
                        onChange={(e) => setRamoAtividade(e.target.value)}
                      >
                        <option value="">Selecione o ramo de atividade...</option>
                        {ramos.map((ramo) => (
                          <option key={ramo} value={ramo}>
                            {ramo}
                          </option>
                        ))}
                      </select>
                    </div>
                  </div>

                  {/* Município */}
                  <div>
                    <label className="text-sm font-bold text-slate-600">
                      Município
                    </label>
                    <div className="mt-1.5 flex h-12 items-center gap-3 rounded-2xl border border-slate-200 bg-slate-50 px-4">
                      <MdLocationOn className="text-xl text-green-700 shrink-0" />
                      <select
                        className="w-full bg-transparent outline-none"
                        value={nomeMunicipio}
                        onChange={(e) => setNomeMunicipio(e.target.value)}
                      >
                        <option value="">Selecione o município...</option>
                        {cidades.map((c) => (
                          <option key={c.nome_municipio} value={c.nome_municipio}>
                            {c.nome_municipio}
                          </option>
                        ))}
                      </select>
                    </div>
                    {pibMedio !== null && (
                      <p className="mt-1 text-xs text-slate-400">
                        PIB médio: R$ {pibMedio.toLocaleString("pt-BR", { minimumFractionDigits: 2 })}
                      </p>
                    )}
                  </div>

                  {/* Bairro */}
                  {nomeMunicipio && (
                    <div>
                      <label className="text-sm font-bold text-slate-600">
                        Bairro
                      </label>
                      <div className="mt-1.5 flex h-12 items-center gap-3 rounded-2xl border border-slate-200 bg-slate-50 px-4">
                        <MdPlace className="text-xl text-green-700 shrink-0" />
                        <select
                          className="w-full bg-transparent outline-none"
                          value={bairro}
                          onChange={(e) => setBairro(e.target.value)}
                        >
                          <option value="">Selecione o bairro...</option>
                          {bairrosFiltrados.map((b) => (
                            <option key={b} value={b}>
                              {b}
                            </option>
                          ))}
                          <option value="INDEFINIDO">Outros</option>
                        </select>
                      </div>
                    </div>
                  )}

                  {/* Capital Social + Porte — side by side */}
                  <div className="grid grid-cols-2 gap-4">
                    <div>
                      <label className="text-sm font-bold text-slate-600">
                        Capital social (R$)
                      </label>
                      <div className="mt-1.5 flex h-12 items-center gap-3 rounded-2xl border border-slate-200 bg-slate-50 px-4">
                        <MdAttachMoney className="text-xl text-green-700 shrink-0" />
                        <input
                          type="number"
                          className="w-full bg-transparent outline-none"
                          placeholder="Ex: 10000"
                          value={capitalSocial}
                          onChange={(e) => setCapitalSocial(e.target.value)}
                        />
                      </div>
                    </div>

                    <div>
                      <label className="text-sm font-bold text-slate-600">
                        Porte da empresa
                      </label>
                      <div className="mt-1.5 flex h-12 items-center gap-3 rounded-2xl border border-slate-200 bg-slate-50 px-4">
                        <MdBusiness className="text-xl text-green-700 shrink-0" />
                        <select
                          className="w-full bg-transparent outline-none"
                          value={porteEmpresa}
                          onChange={(e) => setPorteEmpresa(e.target.value)}
                        >
                          <option value="">Selecione...</option>
                          <option value="01">MEI</option>
                          <option value="03">Micro Empresa</option>
                          <option value="05">Empresa de Pequeno Porte</option>
                          <option value="">Demais</option>
                        </select>
                      </div>
                    </div>
                  </div>

                  {/* Tipo de Logradouro */}
                  <div>
                    <label className="text-sm font-bold text-slate-600">
                      Tipo de logradouro
                    </label>
                    <div className="mt-1.5 flex h-12 items-center gap-3 rounded-2xl border border-slate-200 bg-slate-50 px-4">
                      <MdMap className="text-xl text-green-700 shrink-0" />
                      <select
                        className="w-full bg-transparent outline-none"
                        value={tipoLogradouro}
                        onChange={(e) => setTipoLogradouro(e.target.value)}
                      >
                        <option value="">Selecione o tipo de logradouro...</option>
                        {logradouros.map((tipo) => (
                          <option key={tipo} value={tipo}>
                            {tipo}
                          </option>
                        ))}
                      </select>
                    </div>
                  </div>

                  {formError && (
                    <div className="flex items-center gap-2 rounded-2xl border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-700">
                      <MdError className="shrink-0 text-lg" />
                      {formError}
                    </div>
                  )}

                  <button
                    onClick={handleSubmit}
                    disabled={loading}
                    className="flex h-12 w-full items-center justify-center gap-3 rounded-2xl bg-green-700 font-bold text-white shadow-lg shadow-green-700/20 hover:bg-green-800 disabled:opacity-60"
                  >
                    {loading ? (
                      <>
                        <MdHourglassEmpty className="animate-spin text-xl" />
                        Analisando...
                      </>
                    ) : (
                      <>
                        <MdSearch className="text-xl" />
                        Descobrir Probabilidade
                      </>
                    )}
                  </button>
                </div>
              </div>

              <div className="flex flex-col space-y-6 h-full">
                {prediction ? (() => {
                  const pct = prediction.adjusted_probability !== null ? Math.round(prediction.adjusted_probability * 100) : null;
                  const level = pct !== null && pct >= 80 ? "high" : pct !== null && pct >= 60 ? "mid" : "low";
                  const borderColor = level === "high" ? "border-green-700" : level === "mid" ? "border-amber-500" : "border-red-500";
                  const textColor = level === "high" ? "text-green-800" : level === "mid" ? "text-amber-700" : "text-red-700";
                  const bgColor = level === "high" ? "bg-green-50" : level === "mid" ? "bg-amber-50" : "bg-red-50";
                  const badgeBg = level === "high" ? "bg-green-100 text-green-700" : level === "mid" ? "bg-amber-100 text-amber-700" : "bg-red-100 text-red-700";
                  const label = pct !== null && pct >= 80 ? "Excelente" : pct !== null && pct >= 70 ? "Bom" : pct !== null && pct >= 60 ? "Moderado" : "Baixo";
                  const headline = level === "high"
                    ? "Região com alto potencial comercial"
                    : level === "mid"
                    ? "Região com potencial moderado"
                    : "Região com baixo potencial comercial";
                  const description = level === "high"
                    ? "Esta localização apresenta boa demanda e perfil favorável para o segmento informado."
                    : level === "mid"
                    ? "Esta localização apresenta potencial moderado. Avalie com cuidado antes de investir."
                    : "Esta localização pode apresentar desafios para o segmento informado. Considere avaliar outras regiões.";

                  return (
                    <>
                      <div className="rounded-3xl bg-white p-8 shadow-sm">
                        <div className="grid gap-6 md:grid-cols-[220px_1fr] items-center text-center md:text-left">
                          <div className={`flex h-52 w-52 items-center justify-center rounded-full border-[16px] ${borderColor} ${bgColor} mx-auto md:mx-0`}>
                            <div className="text-center">
                              <strong className={`text-6xl font-black ${textColor}`}>
                                {pct !== null ? `${pct}%` : "—"}
                              </strong>
                              <p className="mt-1 text-sm font-bold text-slate-600">
                                {label}
                              </p>
                            </div>
                          </div>

                          <div className="flex flex-col justify-center">
                            <span className={`mb-3 w-fit rounded-full px-4 py-2 text-xs font-bold uppercase ${badgeBg} mx-auto md:mx-0`}>
                              Probabilidade de sucesso
                            </span>

                            <h2 className="text-3xl font-black">
                              {headline}
                            </h2>

                            <p className="mt-3 text-slate-500">
                              {description}
                            </p>
                          </div>
                        </div>
                      </div>

                      <div className="grid gap-4 md:grid-cols-2">
                        <DataCard
                          icon={<MdGroups />}
                          title="Predição"
                          value={level === "high" ? "Favorável" : level === "mid" ? "Moderado" : "Desfavorável"}
                          description={level === "high" ? "O modelo indica sucesso" : level === "mid" ? "Resultado incerto" : "O modelo indica risco"}
                        />

                        <DataCard
                          icon={<MdTrendingUp />}
                          title="Probabilidade"
                          value={pct !== null ? `${pct}%` : "—"}
                          description="Probabilidade ajustada de sucesso"
                        />
                      </div>

                      <div className="grid gap-4 md:grid-cols-3">
                        <DataCard
                          icon={<MdHistory />}
                          title="Amostra Histórica"
                          value={String(prediction.historical_sample_count)}
                          description="Empresas no histórico"
                        />

                        <DataCard
                          icon={<MdBarChart />}
                          title="Nível de Evidência"
                          value={prediction.evidence_level ? prediction.evidence_level.charAt(0).toUpperCase() + prediction.evidence_level.slice(1) : "—"}
                          description="Confiabilidade dos dados"
                        />

                        <DataCard
                          icon={<MdAttachMoney />}
                          title="PIB médio"
                          value={pibMedio !== null ? `R$ ${Math.round(pibMedio).toLocaleString("pt-BR")}` : "—"}
                          description="Região selecionada"
                        />
                      </div>

                      {prediction.historical_sample_count === 0 && (
                        <div className="flex items-center gap-3 rounded-2xl border border-blue-200 bg-blue-50 px-5 py-4 text-sm text-blue-800">
                          <MdInfo className="shrink-0 text-xl" />
                          Nenhum registro histórico encontrado para esta combinação de município/ramo de atividade. A probabilidade ajustada reflete a falta de evidência histórica.
                        </div>
                      )}
                    </>
                  );
                })() : (
                  <div className="flex flex-col items-center justify-center rounded-3xl bg-white p-12 shadow-sm text-center flex-1 min-h-[550px]">
                    <div className="flex h-20 w-20 items-center justify-center rounded-full bg-green-100 text-4xl text-green-700">
                      <MdSearch />
                    </div>
                    <h3 className="mt-6 text-2xl font-black text-slate-700">
                      Aguardando consulta
                    </h3>
                    <p className="mt-2 max-w-md text-slate-500">
                      Preencha os dados do seu negócio e clique em
                      &ldquo;Descobrir Probabilidade&rdquo; para ver a análise.
                    </p>
                  </div>
                )}
              </div>
            </section>

            <section className="mt-8 grid gap-6 lg:grid-cols-[1.2fr_0.8fr] items-stretch">
              <div className="overflow-hidden rounded-3xl bg-white shadow-sm">
                <div className="p-6">
                  <h3 className="text-xl font-black">Mapa da região</h3>
                  <p className="text-sm text-slate-500">
                    Área analisada, concorrentes e pontos estratégicos.
                  </p>
                </div>

                <div className="relative h-80 bg-green-100">
                  <div className="absolute inset-0 bg-[url('https://tile.openstreetmap.org/12/2047/1362.png')] bg-cover opacity-60" />

                  <div className="absolute left-1/2 top-1/2 h-44 w-44 -translate-x-1/2 -translate-y-1/2 rounded-full border-2 border-green-700 bg-green-500/20" />

                  <div className="absolute left-1/2 top-1/2 flex h-11 w-11 -translate-x-1/2 -translate-y-1/2 items-center justify-center rounded-full bg-green-700 text-white shadow-lg">
                    <MdLocationOn className="text-2xl" />
                  </div>

                  <span className="absolute left-[25%] top-[30%] h-4 w-4 rounded-full bg-red-500" />
                  <span className="absolute left-[68%] top-[38%] h-4 w-4 rounded-full bg-red-500" />
                  <span className="absolute left-[58%] top-[72%] h-4 w-4 rounded-full bg-red-500" />
                </div>
              </div>

              {prediction ? (() => {
                const pct = prediction.adjusted_probability !== null ? Math.round(prediction.adjusted_probability * 100) : null;
                const level = pct !== null && pct >= 80 ? "high" : pct !== null && pct >= 60 ? "mid" : "low";
                const cardBg = level === "high" ? "bg-green-700" : level === "mid" ? "bg-amber-600" : "bg-red-700";
                return (
                  <div className={`rounded-3xl p-8 text-white shadow-sm ${cardBg} flex flex-col justify-between h-full`}>
                    {level === "low" ? <MdError className="text-5xl" /> : <MdCheckCircle className="text-5xl" />}

                    <h3 className="mt-5 text-2xl font-black">
                      Recomendação SEMEAR
                    </h3>

                    <p className="mt-3 text-white/90">
                      {level === "high"
                        ? "Recomendamos abrir nesta região. O ponto apresenta boas condições de mercado para o segmento informado."
                        : level === "mid"
                        ? "O ponto apresenta potencial moderado. Analise outros fatores antes de tomar sua decisão."
                        : "Não recomendamos abrir nesta região no momento. Considere avaliar outros locais ou segmentos."}
                    </p>

                    <div className="mt-6 space-y-3 text-sm font-semibold">
                      {level === "high" ? (
                        <>
                          <p>✓ Potencial identificado pelo modelo</p>
                          <p>✓ Condições favoráveis na região</p>
                        </>
                      ) : level === "mid" ? (
                        <>
                          <p>⚠ Potencial moderado identificado</p>
                          <p>⚠ Avalie fatores complementares</p>
                        </>
                      ) : (
                        <>
                          <p>✗ Condições desfavoráveis identificadas</p>
                          <p>✗ Considere avaliar outra localização</p>
                        </>
                      )}
                    </div>
                  </div>
                );
              })() : (
                <div className="rounded-3xl bg-slate-200 p-8 text-slate-500 shadow-sm flex flex-col justify-center items-center text-center h-full min-h-[300px]">
                  <MdHourglassEmpty className="text-5xl" />
                  <h3 className="mt-5 text-2xl font-black text-slate-600">
                    Recomendação SEMEAR
                  </h3>
                  <p className="mt-3 max-w-sm">
                    A recomendação será exibida após a análise.
                  </p>
                </div>
              )}
            </section>
          </div>
        </section>
      </main>
    </div>
  );
}

function DataCard({
  icon,
  title,
  value,
  description,
}: {
  icon: React.ReactNode;
  title: string;
  value: string;
  description: string;
}) {
  return (
    <div className="rounded-3xl bg-white p-6 shadow-sm">
      <div className="flex h-12 w-12 items-center justify-center rounded-2xl bg-green-100 text-2xl text-green-700">
        {icon}
      </div>

      <p className="mt-5 text-sm font-bold text-slate-500">{title}</p>
      <h3 className="mt-1 text-2xl font-black">{value}</h3>
      <p className="mt-1 text-sm text-slate-500">{description}</p>
    </div>
  );
}