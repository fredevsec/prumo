"use strict";
// Minutos contados da meia-noite. 22h40 da véspera é -80.
const AGORA = -80, EQUIPES = 5, FROTA = 150, TETO = 10;
const SAIDAS = [[345, 121], [360, 128], [375, 135], [390, 143], [405, 146], [420, 147]];
const BASE = [
  ["2104", "Freio com pouca pressão", "Mecânica", "em estoque", 150, 545],
  ["1187", "Porta do meio não fecha", "Elétrica", "em estoque", 70, 330],
  ["3321", "Vazamento no radiador", "Mecânica", "em estoque", 120, 505],
  ["1932", "Elevador de cadeira travado", "Elétrica", "chega às 9h", 90, 660],
  ["2250", "Pneu dianteiro gasto", "Borracharia", "em estoque", 40, 210],
  ["4016", "Para-brisa trincado", "Funilaria", "chega às 9h", 110, 690],
  ["2768", "Farol direito apagado", "Elétrica", "em estoque", 30, 440],
  ["1045", "Correia do alternador", "Mecânica", "em estoque", 95, 375],
  ["3390", "Banco solto no fundo", "Funilaria", "não precisa", 45, 470],
  ["2611", "Ar-condicionado sem frio", "Elétrica", "em estoque", 180, 620],
  ["1508", "Limpeza interna", "Limpeza", "não precisa", 50, 405],
  ["3877", "Embreagem patinando", "Mecânica", "chega às 9h", 320, 980],
  ["2093", "Espelho quebrado", "Funilaria", "em estoque", 25, 300],
  ["4102", "Bateria não segura carga", "Elétrica", "em estoque", 35, 415],
].map(([id, defeito, setor, peca, servico, previsto]) => ({ id, defeito, setor, peca, servico, previsto, prior: false }));
const COLUNAS = [["id", "Carro"], ["defeito", "Defeito"], ["setor", "Setor"], ["peca", "Peça"], ["servico", "Serviço"], ["previsao", "Fica pronto"]];

const $ = (id) => document.getElementById(id);
const url = new URL(location.href);
let carros = BASE, estado = url.searchParams.get("estado");
let ordem = { campo: "urgencia", sobe: true };

// Texto entra sempre como texto, nunca como HTML
function el(tag, props = {}, ...filhos) {
  const e = document.createElement(tag);
  for (const [k, v] of Object.entries(props)) k in e ? (e[k] = v) : e.setAttribute(k, v);
  e.append(...filhos);
  return e;
}
const hora = (m) => { const t = (m + 1440) % 1440, r = t % 60; return `${Math.floor(t / 60)}h${r ? String(r).padStart(2, "0") : ""}`; };
const dura = (m) => (m < 60 ? `${m} min` : `${Math.floor(m / 60)}h${m % 60 ? String(m % 60).padStart(2, "0") : ""}`);
const plural = (n, um, varios) => `${n} ${n === 1 ? um : varios}`;
const previsao = (c) => (c.prior ? AGORA + c.servico : c.previsto);
const livres = () => EQUIPES - carros.filter((c) => c.prior).length;
const semPeca = (c) => c.peca.startsWith("chega");
const limpo = (t) => t.trim().toLowerCase().normalize("NFD").replace(/\p{M}/gu, "");
// Quantas saídas da manhã o carro perde sem prioridade. Não muda com o clique, para a linha não fugir do dedo.
const perde = (c) => SAIDAS.filter(([m]) => c.previsto > m).length;
const urgencia = (a, b) => perde(b) - perde(a) || semPeca(a) - semPeca(b) || a.servico - b.servico;

function saldos() {
  return SAIDAS.map(([m, escalados]) => {
    const prontos = FROTA - carros.filter((c) => previsao(c) > m).length;
    return { m, escalados, prontos, saldo: prontos - escalados };
  });
}

// Primeira saída com falta em que o carro faria diferença
const saidaPerdida = (c) => saldos().find((s) => s.saldo < 0 && previsao(c) > s.m);
const podePriorizar = (c) => !c.prior && !semPeca(c) && Boolean(saidaPerdida(c));

function desenharResposta() {
  const s = saldos(), pior = s.reduce((a, b) => (b.saldo < a.saldo ? b : a)), falta = s.find((x) => x.saldo < 0);
  $("titulo").textContent = falta
    ? `${pior.saldo === -1 ? "Falta" : "Faltam"} ${plural(-pior.saldo, "carro", "carros")} para a saída das ${hora(pior.m)}`
    : "Há carro para todas as saídas da manhã";
  $("explica").textContent = falta
    ? `O aperto começa às ${hora(falta.m)}. Antes disso há carro para todas as linhas.`
    : pior.saldo ? `A menor folga é de ${plural(pior.saldo, "carro", "carros")}, às ${hora(pior.m)}.`
      : `Sem folga às ${hora(pior.m)}. Se um carro quebrar, uma linha fica sem.`;
  $("saldo").replaceChildren(...s.map((x) => {
    const barra = el("span", { className: x.saldo > TETO ? "barra cortada" : "barra" });
    barra.style.setProperty("--t", Math.min(1, Math.abs(x.saldo) / TETO));
    const valor = el("span", { className: x.saldo < 0 ? "valor falta" : "valor" }, x.saldo < 0 ? `−${-x.saldo}` : x.saldo ? `+${x.saldo}` : "0");
    const esq = el("span"), dir = el("span");
    if (x.saldo < 0) { esq.append(barra); dir.append(valor); } else { esq.append(valor); dir.append(barra); }
    return el("tr", {}, el("th", { scope: "row" }, hora(x.m)), el("td", { className: "n" }, String(x.escalados)),
      el("td", { className: "n" }, String(x.prontos)), el("td", {}, el("div", { className: "regua" }, esq, dir)));
  }));
}

function botaoPrior(c, onde) {
  const b = el("button", { type: "button", id: `${onde}-${c.id}`, disabled: !c.prior && livres() === 0 }, c.prior ? "Tirar" : "Priorizar",
    el("span", { className: "oculto" }, c.prior ? ` prioridade do carro ${c.id}` : ` carro ${c.id}`));
  b.onclick = () => trocarPrioridade(c);
  return b;
}

function desenharPrior() {
  const n = livres(), marcados = carros.filter((c) => c.prior), candidatos = n ? carros.filter(podePriorizar).sort(urgencia) : [];
  $("equipes").textContent = !n ? "As 5 equipes da noite já têm carro." : candidatos.length
    ? `${plural(n, "equipe livre", "equipes livres")} esta noite. Com peça na mão, estes ficam prontos antes:`
    : `${plural(n, "equipe livre", "equipes livres")} esta noite.`;
  const lista = [...marcados, ...candidatos.slice(0, Math.max(0, EQUIPES - marcados.length))].sort(urgencia);
  $("prior").replaceChildren(...lista.map((c) => el("li", {},
    el("span", { className: "prefixo" }, c.id),
    el("span", {}, c.defeito, el("span", { className: "menor" }, c.prior ? `priorizado, pronto às ${hora(previsao(c))}` : `pronto às ${hora(AGORA + c.servico)} em vez de ${hora(c.previsto)}`)),
    botaoPrior(c, "p"))));
}

function ordenarPor(campo, sobe) { ordem = { campo, sobe }; $("ordem").value = campo; desenharTabela(); }

function desenharTabela() {
  $("cab").replaceChildren(...COLUNAS.map(([campo, nome]) => {
    const ativa = ordem.campo === campo;
    const b = el("button", { type: "button", id: `o-${campo}` }, nome, el("span", { ariaHidden: "true" }, ativa ? (ordem.sobe ? " ↑" : " ↓") : ""));
    b.onclick = () => { ordenarPor(campo, ativa ? !ordem.sobe : true); $(`o-${campo}`).focus(); };
    const th = el("th", { scope: "col", role: "columnheader", className: campo === "servico" || campo === "previsao" ? "n" : "" }, b);
    if (ativa) th.setAttribute("aria-sort", ordem.sobe ? "ascending" : "descending");
    return th;
  }), el("th", { scope: "col", role: "columnheader" }, el("span", { className: "oculto" }, "Ação")));

  const busca = limpo($("busca").value), setor = $("setor").value, atrasa = $("atrasa").checked;
  const valor = (c) => (ordem.campo === "previsao" ? previsao(c) : c[ordem.campo]);
  const lista = carros.filter((c) => (!busca || limpo(`${c.id} ${c.defeito}`).includes(busca))
    && (!setor || c.setor === setor) && (!atrasa || saidaPerdida(c)))
    .sort((a, b) => { if (ordem.campo === "urgencia") return urgencia(a, b); const x = valor(a), y = valor(b); return (typeof x === "number" ? x - y : x.localeCompare(y, "pt-BR")) * (ordem.sobe ? 1 : -1); });

  $("corpo").replaceChildren(...lista.map((c) => {
    const perdida = saidaPerdida(c);
    const td = (p, ...f) => el("td", { role: "cell", ...p }, ...f);
    return el("tr", { role: "row" }, el("th", { scope: "row", role: "rowheader", className: "prefixo" }, c.id),
      td({}, c.defeito), td({ "data-r": "Setor:" }, c.setor), td({ "data-r": "Peça:" }, c.peca),
      td({ className: "n", "data-r": "Serviço:" }, dura(c.servico)),
      td({ className: "n", "data-r": "Pronto:" }, el("span", { className: perdida ? "falta" : "" }, hora(previsao(c)) + (perdida ? `, perde a das ${hora(perdida.m)}` : ""))),
      td({}, c.prior || podePriorizar(c) ? botaoPrior(c, "t") : ""));
  }));
  $("conta").textContent = `${lista.length} de ${plural(carros.length, "carro", "carros")}`;
  const nada = lista.length === 0;
  $("lista").hidden = nada;
  aviso(nada && "Nenhum carro com esses filtros", "Mude a busca ou veja todos os carros parados.", "Limpar filtros", () => {
    $("busca").value = ""; $("setor").value = ""; $("atrasa").checked = false; desenhar(); $("busca").focus();
  });
}

function aviso(titulo, texto, botao, acao) {
  const a = $("aviso");
  a.hidden = !titulo;
  a.replaceChildren();
  if (!titulo) return;
  a.append(el("h3", { className: "prefixo" }, titulo), el("p", {}, texto));
  if (botao) a.append(el("button", { type: "button", onclick: acao }, botao));
}

// O botão troca de texto e continua no mesmo lugar, então desfazer fica onde o foco já está
function trocarPrioridade(c) {
  carros = carros.map((x) => (x.id === c.id ? { ...x, prior: !x.prior } : x));
  desenhar();
  if (!document.activeElement?.id) $("titulo").focus();
  $("feito").textContent = `Carro ${c.id} ${c.prior ? "sem prioridade" : "priorizado"}. ${$("titulo").textContent}.`;
}

function desenhar() {
  const foco = document.activeElement?.id;
  desenharResposta(); desenharPrior(); desenharTabela();
  if (foco && document.activeElement?.id !== foco) $(foco)?.focus({ preventScroll: true });
}

function mostrarEstado() {
  const dupla = document.querySelector(".dupla"), filtros = document.querySelector(".filtros"), secao = $("parados");
  const normal = !["carregando", "erro", "vazio"].includes(estado);
  dupla.hidden = estado === "erro"; filtros.hidden = !normal && estado !== "carregando"; filtros.inert = estado === "carregando"; $("lista").hidden = !normal && estado !== "carregando";
  secao.ariaBusy = String(estado === "carregando");
  if (normal) return desenhar();
  if (estado === "carregando") {
    $("titulo").textContent = "Lendo a escala e a oficina";
    $("lido").textContent = "";
    $("explica").textContent = "O saldo aparece quando as duas listas chegarem.";
    const osso = (t) => { const o = el("span", { className: "osso" }); o.style.setProperty("--t", `${t}%`); return o; };
    $("equipes").textContent = "Procurando o que dá para adiantar esta noite.";
    $("saldo").replaceChildren(...SAIDAS.map(([m]) => el("tr", {}, el("th", { scope: "row" }, hora(m)), el("td"), el("td"), el("td", {}, el("div", { className: "regua" }, osso(60))))));
    $("prior").replaceChildren(...[70, 55, 80, 62, 74].map((t) => el("li", {}, osso(t))));
    $("cab").replaceChildren(...COLUNAS.map(([, nome]) => el("th", { scope: "col" }, nome)));
    $("corpo").replaceChildren(...[70, 55, 80, 62, 74].map((t) => el("tr", {}, el("td", { colSpan: 7 }, osso(t)))));
  } else if (estado === "erro") {
    $("titulo").textContent = "Não deu para ler a oficina";
    $("explica").textContent = "Sem a lista de carros parados, o saldo da manhã não é confiável e por isso não aparece.";
    $("lido").textContent = "Última leitura boa às 22h31";
    aviso("A conexão com a oficina caiu", "A escala continua salva. Tente de novo ou ligue para o encarregado da noite.", "Tentar de novo", () => {
      estado = null; $("lido").textContent = "Lido às 22h40"; aviso(); mostrarEstado(); $("titulo").focus();
    });
  } else {
    carros = []; desenharResposta();
    document.querySelector("[aria-labelledby=t-prior]").hidden = true;
    aviso("Nenhum carro na oficina", "Quando a oficina receber um carro, ele aparece aqui com o defeito e a previsão.");
  }
}

$("setor").append(...[...new Set(BASE.map((c) => c.setor))].sort().map((s) => el("option", { value: s }, s)));
$("ordem").append(el("option", { value: "urgencia" }, "Mais urgentes primeiro"), ...COLUNAS.map(([v, nome]) => el("option", { value: v }, nome)));
$("ordem").addEventListener("change", () => ordenarPor($("ordem").value, true));
document.querySelector(".filtros").addEventListener("submit", (e) => e.preventDefault());
for (const id of ["busca", "setor", "atrasa"]) $(id).addEventListener("input", desenhar);
mostrarEstado();
