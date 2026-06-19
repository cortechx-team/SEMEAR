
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
} from "react-icons/md";
import { useNavigate } from "react-router-dom";

export default function Dashboard() {
  const navigate = useNavigate();

  function handleLogout() {
    localStorage.removeItem("semearAuthenticatedUser");
    navigate("/login");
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
            <section className="grid gap-6 lg:grid-cols-[0.85fr_1.15fr]">
              <div className="rounded-3xl bg-white p-8 shadow-sm">
                <span className="rounded-full bg-green-100 px-4 py-2 text-xs font-bold uppercase text-green-700">
                  Nova consulta
                </span>

                <h2 className="mt-5 text-4xl font-black leading-tight">
                  Análise de Ponto Comercial
                </h2>

                <p className="mt-3 text-slate-500">
                  Informe seu segmento e a localização desejada para descobrir o
                  potencial da região.
                </p>

                <div className="mt-8 space-y-5">
                  <div>
                    <label className="text-sm font-bold text-slate-600">
                      Qual o segmento do seu negócio?
                    </label>

                    <div className="mt-2 flex h-14 items-center gap-3 rounded-2xl border border-slate-200 bg-slate-50 px-4">
                      <MdStore className="text-xl text-green-700" />
                      <input
                        className="w-full bg-transparent outline-none"
                        placeholder="Ex: Farmácia, Pizzaria, Cafeteria..."
                      />
                    </div>
                  </div>

                  <div>
                    <label className="text-sm font-bold text-slate-600">
                      Digite o endereço, bairro ou CEP
                    </label>

                    <div className="mt-2 flex h-14 items-center gap-3 rounded-2xl border border-slate-200 bg-slate-50 px-4">
                      <MdLocationOn className="text-xl text-green-700" />
                      <input
                        className="w-full bg-transparent outline-none"
                        placeholder="Ex: Av. Paulista, 1000"
                      />
                    </div>
                  </div>

                  <button className="flex h-14 w-full items-center justify-center gap-3 rounded-2xl bg-green-700 font-bold text-white shadow-lg shadow-green-700/20 hover:bg-green-800">
                    <MdSearch className="text-xl" />
                    Descobrir Probabilidade
                  </button>
                </div>
              </div>

              <div className="space-y-6">
                <div className="rounded-3xl bg-white p-8 shadow-sm">
                  <div className="grid gap-6 md:grid-cols-[220px_1fr]">
                    <div className="flex h-52 w-52 items-center justify-center rounded-full border-[16px] border-green-700 bg-green-50">
                      <div className="text-center">
                        <strong className="text-6xl font-black text-green-800">
                          85%
                        </strong>
                        <p className="mt-1 text-sm font-bold text-slate-600">
                          Excelente
                        </p>
                      </div>
                    </div>

                    <div className="flex flex-col justify-center">
                      <span className="mb-3 w-fit rounded-full bg-green-100 px-4 py-2 text-xs font-bold uppercase text-green-700">
                        Probabilidade de sucesso
                      </span>

                      <h2 className="text-3xl font-black">
                        Região com alto potencial comercial
                      </h2>

                      <p className="mt-3 text-slate-500">
                        Esta localização apresenta boa demanda, baixa
                        concorrência e perfil de clientes favorável para o
                        segmento informado.
                      </p>
                    </div>
                  </div>
                </div>

                <div className="grid gap-4 md:grid-cols-3">
                  <DataCard
                    icon={<MdGroups />}
                    title="Concorrência"
                    value="Baixo"
                    description="Poucos negócios similares"
                  />

                  <DataCard
                    icon={<MdTrendingUp />}
                    title="Potencial de clientes"
                    value="Alto"
                    description="Boa demanda na região"
                  />

                  <DataCard
                    icon={<MdAttachMoney />}
                    title="Custo médio"
                    value="R$ 72/m²"
                    description="Média comercial local"
                  />
                </div>
              </div>
            </section>

            <section className="mt-6 grid gap-6 lg:grid-cols-[1fr_0.8fr]">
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

              <div className="rounded-3xl bg-green-700 p-6 text-white shadow-sm">
                <MdCheckCircle className="text-5xl" />

                <h3 className="mt-5 text-2xl font-black">
                  Recomendação SEMEAR
                </h3>

                <p className="mt-3 text-green-50">
                  Recomendamos abrir nesta região. O ponto apresenta boas
                  condições de mercado, demanda alta e baixa concorrência.
                </p>

                <div className="mt-6 space-y-3 text-sm font-semibold">
                  <p>✓ Alta demanda</p>
                  <p>✓ Baixa concorrência</p>
                  <p>✓ Bom fluxo comercial</p>
                  <p>✓ Potencial de crescimento</p>
                </div>
              </div>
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