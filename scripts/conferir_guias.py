#!/usr/bin/env python3
"""Compara a versão coberta por cada guia com a versão atual na fonte oficial.

Diz se a linha coberta ainda é a atual. Não diz se a correção instalada é segura: isso está nos avisos.
Só lê. Não altera guia, não usa chave e não envia nada além do nome público da tecnologia.

    python scripts/conferir_guias.py                 todas (no macOS e no Linux, python3)
    python scripts/conferir_guias.py --so react,go   só estas
    python scripts/conferir_guias.py --json          para o assistente

Saída: 0 tudo na linha atual, 1 há guia para revisar, 2 alguma fonte não respondeu, 3 erro de uso.
"""
from __future__ import annotations

import argparse
import http.client
import json
import re
import sys
import threading
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from pathlib import Path
from urllib.parse import urlsplit

RAIZ = Path(__file__).resolve().parent.parent
MAPA = RAIZ / "guides" / "fontes.json"
PRAZO_S = 20
LIMITE_BYTES = 3_000_000

# O endereço é montado aqui, não no mapa. Mudar o mapa não abre site novo.
FIXOS = {
    "node": "https://nodejs.org/dist/index.json",
    "python": "https://www.python.org/api/v2/downloads/release/?is_published=true&pre_release=false&version=3",
    "go": "https://go.dev/dl/?mode=json",
    "php": "https://www.php.net/releases/index.php?json",
    "dotnet": "https://builds.dotnet.microsoft.com/dotnet/release-metadata/releases-index.json",
    "java": "https://api.adoptium.net/v3/info/available_releases",
    "swift": "https://www.swift.org/api/v1/install/releases.json",
    "dart": "https://storage.googleapis.com/dart-archive/channels/stable/release/latest/VERSION",
    "ruby": "https://cache.ruby-lang.org/pub/ruby/index.txt",
    "solidity": "https://binaries.soliditylang.org/bin/list.json",
    "postgresql": "https://www.postgresql.org/versions.json",
    "kubernetes": "https://dl.k8s.io/release/stable.txt",
    "lua": "https://www.lua.org/versions.html",
    "gcc": "https://gcc.gnu.org/releases.html",
}
COM_NOME = {
    "npm": ("https://registry.npmjs.org/{}/latest", r"(@[a-z0-9-]+/)?[a-z0-9.-]+"),
    "pypi": ("https://pypi.org/pypi/{}/json", r"[A-Za-z0-9._-]+"),
    "crates": ("https://crates.io/api/v1/crates/{}", r"[a-z0-9_-]+"),
    "github": ("https://github.com/{}/releases/latest", r"[A-Za-z0-9-]+/[A-Za-z0-9._-]+"),
}

# Só letra, número, hífen e sublinhado. Recusa .., unidade, rede (\\servidor) e barra invertida
CAMINHO = re.compile(r"([A-Za-z0-9_-]+/)*[A-Za-z0-9_-]+\.md")

# Onde o assistente pode ler notas e avisos. Fora daqui, o endereço do mapa não é repassado.
OFICIAIS = {
    "cheatsheetseries.owasp.org", "dart.dev", "dev.mysql.com", "developer.apple.com", "discuss.elastic.co",
    "doc.rust-lang.org", "docs.python.org", "docs.soliditylang.org", "expo.dev", "fastapi.tiangolo.com", "fluentbit.io",
    "gcc.gnu.org", "go.dev", "kotlinlang.org", "kubernetes.io", "learn.microsoft.com", "nextjs.org", "nodejs.org",
    "openjdk.org", "pkg.go.dev", "react.dev", "reactnative.dev", "releases.llvm.org", "rustsec.org", "support.apple.com",
    "www.elastic.co", "www.lua.org", "www.oracle.com", "www.php.net", "www.postgresql.org", "www.python.org",
    "www.rabbitmq.com", "www.ruby-lang.org", "www.typescriptlang.org", "www.w3.org",
}
DONOS_NO_GITHUB = {
    "JetBrains", "anza-xyz", "argoproj", "bitcoinjs", "dart-lang", "dotnet", "ethers-io", "expo", "facebook", "fastapi",
    "fluent", "llvm", "medusajs", "microsoft", "nestjs", "panva", "php", "prisma", "rabbitmq", "redis", "swiftlang",
    "tokio-rs", "tronprotocol", "vercel",
}


class Falha(Exception):
    """Motivo curto que pode ir para a tela."""


class MapaInvalido(Exception):
    """guides/fontes.json não pode ser usado."""


class SemDesvio(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *_args, **_kwargs):
        return None


ABRIDOR = urllib.request.build_opener(SemDesvio)


def buscar(url: str) -> tuple[int, str, str]:
    """Devolve código, destino do desvio e corpo. Nunca segue desvio."""
    caixa: list = []

    def tentar() -> None:
        try:
            caixa.append(_buscar(url))
        except Exception as erro:  # repassado para quem chamou, logo abaixo
            caixa.append(erro)

    # O timeout do urllib vale por leitura. Servidor que goteja passaria dele para sempre.
    linha = threading.Thread(target=tentar, daemon=True)
    linha.start()
    linha.join(PRAZO_S)
    if not caixa:
        raise Falha("demorou demais")
    if isinstance(caixa[0], Exception):
        raise caixa[0]
    return caixa[0]


def _buscar(url: str) -> tuple[int, str, str]:
    pedido = urllib.request.Request(url, headers={"User-Agent": "prumo-conferir-guias", "Accept": "*/*"})
    try:
        with ABRIDOR.open(pedido, timeout=PRAZO_S) as resposta:
            corpo = bytearray()
            while parte := resposta.read1(65536):
                corpo += parte
                if len(corpo) > LIMITE_BYTES:
                    raise Falha("resposta grande demais")
            # Lista cortada no meio mostraria versão antiga como se fosse a última
            tamanho = resposta.headers.get("Content-Length") or ""
            if tamanho.isdecimal() and int(tamanho) != len(corpo):
                raise Falha("resposta incompleta")
            return resposta.status, "", corpo.decode("utf-8", "replace")
    except urllib.error.HTTPError as erro:
        with erro:
            if erro.code in (301, 302, 303, 307, 308):
                return erro.code, erro.headers.get("Location") or "", ""
            raise Falha(f"respondeu {erro.code}") from erro
    except (OSError, http.client.HTTPException, ValueError) as erro:
        raise Falha("sem resposta válida") from erro


def numeros(texto: object) -> tuple[int, ...]:
    """Só versão estável e curta: 19, 19.3 ou 19.3.1. O resto é recusado."""
    if not isinstance(texto, str) or not re.fullmatch(r"[0-9]{1,5}(\.[0-9]{1,5}){0,3}", texto):
        raise Falha("versão fora do formato")
    return tuple(int(n) for n in texto.split("."))


def maior(textos) -> str:
    """Maior versão estável da lista. Prévia e nome estranho ficam de fora."""
    boas = []
    for texto in textos:
        try:
            boas.append((numeros(texto), texto))
        except Falha:
            continue
    if not boas:
        raise Falha("nenhuma versão estável na resposta")
    return max(boas)[1]


def extrair(tipo: str, corpo: str) -> str:
    if tipo == "kubernetes":
        return corpo.strip().removeprefix("v")
    if tipo == "ruby":
        return maior(re.findall(r"^ruby-([0-9.]+)\t", corpo, re.M))
    if tipo == "lua":
        return maior(re.findall(r"\bLua ([0-9]+\.[0-9]+\.[0-9]+)(?![-.\w])", corpo))
    if tipo == "gcc":
        return maior(re.findall(r">GCC ([0-9]+\.[0-9]+)<", corpo))
    dado = json.loads(corpo)
    if tipo == "php":
        return maior(v["version"] for v in dado.values())
    if tipo == "node":
        return maior(v["version"].removeprefix("v") for v in dado)
    if tipo == "python":
        return maior(v["name"].removeprefix("Python ") for v in dado)
    if tipo == "go":
        return maior(v["version"].removeprefix("go") for v in dado if v["stable"])
    if tipo == "dotnet":
        return maior(v["latest-release"] for v in dado["releases-index"])
    if tipo == "java":
        return str(dado["most_recent_lts"])
    if tipo == "swift":
        return maior(v["name"] for v in dado)
    if tipo == "solidity":
        return dado["latestRelease"]
    if tipo == "postgresql":
        return maior(f"{v['major']}.{v['latestMinor']}" for v in dado if v["current"])
    if tipo == "pypi":
        return dado["info"]["version"]
    if tipo == "crates":
        return dado["crate"]["max_stable_version"]
    return dado["version"]  # npm e dart


def versao_atual(tipo: str, nome: str | None) -> str:
    if tipo in FIXOS:
        url = FIXOS[tipo]
    elif tipo in COM_NOME:
        modelo, formato = COM_NOME[tipo]
        if not isinstance(nome, str) or not re.fullmatch(formato, nome) or ".." in nome:
            raise Falha("nome inválido no mapa")
        url = modelo.format(nome)
    else:
        raise Falha("tipo de fonte desconhecido")

    codigo, destino, corpo = buscar(url)
    if tipo == "github":
        try:
            alvo = urlsplit(destino)
        except ValueError as erro:
            raise Falha("desvio inesperado") from erro
        # Projeto renomeado ou transferido também cai aqui, para uma pessoa olhar
        achado = re.fullmatch(rf"/{re.escape(nome)}/releases/tag/[A-Za-z-]*?v?([0-9.]+)", alvo.path, re.I | re.A)
        if codigo != 302 or alvo.scheme != "https" or alvo.netloc != "github.com" or alvo.query or alvo.fragment or not achado:
            raise Falha("desvio inesperado")
        versao = achado.group(1)
    elif codigo != 200:
        raise Falha("desvio inesperado")
    else:
        try:
            versao = extrair(tipo, corpo)
        except (ValueError, KeyError, TypeError, AttributeError, RecursionError) as erro:
            raise Falha("resposta em formato novo") from erro
    numeros(versao)
    return versao


def cabecalho(guia: str) -> tuple[date, str]:
    """Data do guia e o que vem depois dela na mesma linha."""
    pasta = (RAIZ / "guides").resolve()
    try:
        # resolve() segue atalho. Abre o endereço já conferido, não o original
        caminho = (pasta / guia).resolve(strict=True)
        if not caminho.is_relative_to(pasta) or not caminho.is_file():
            raise Falha("guia fora da pasta")
        texto = caminho.read_text(encoding="utf-8")
    except (OSError, RuntimeError, ValueError) as erro:
        raise Falha("não deu para ler o guia") from erro
    achado = re.search(r"^Conferido em ([0-9]{2})/([0-9]{2})/([0-9]{4})(.*)$", texto, re.M)
    if not achado:
        raise Falha("guia sem data")
    dia, mes, ano = map(int, achado.groups()[:3])
    try:
        return date(ano, mes, dia), achado.group(4)
    except ValueError as erro:
        raise Falha("guia com data inválida") from erro


def ha_linha_nova(coberta: str, atual: str) -> bool:
    """Compara só até a precisão que o guia promete: 19.3 cobre 19.3.9, mas não 19.4."""
    base = numeros(coberta)
    linha = numeros(atual)[: len(base)]
    if linha < base:
        raise Falha(f"a fonte mostra {atual}, menor que a do guia")
    return linha > base


def cita(texto: str, coberta: str, rotulo: str) -> bool:
    """O guia precisa citar a mesma versão do mapa, perto do nome quando há rótulo."""
    return re.search(rf"{re.escape(rotulo)}[^,.]*?(?<![\d.]){re.escape(coberta)}(?!\d)", texto) is not None


def endereco_oficial(url: object) -> bool:
    try:
        alvo = urlsplit(url) if isinstance(url, str) else None
    except ValueError:
        return False
    if alvo is None or alvo.scheme != "https":
        return False
    if alvo.netloc == "github.com":
        return alvo.path.split("/")[1:2] != [] and alvo.path.split("/")[1] in DONOS_NO_GITHUB and ".." not in alvo.path
    return alvo.netloc in OFICIAIS


def ler_mapa() -> dict:
    try:
        mapa = json.loads(MAPA.read_text(encoding="utf-8"))
        validade, itens = mapa["validade_dias"], mapa["tecnologias"]
        certo = type(validade) is int and validade > 0 and isinstance(itens, dict) and len(itens) > 0
        for nome, item in itens.items():
            textos = [nome, item["tipo"], item.get("nome", "-"), item.get("rotulo", "-"), *item["guias"], *item["guias"].values()]
            # Texto do mapa vai para o terminal. Caractere de controle não entra.
            certo = certo and len(item["guias"]) > 0 and all(isinstance(t, str) and t and t.isprintable() for t in textos)
            certo = certo and all(CAMINHO.fullmatch(guia) for guia in item["guias"])
    except (OSError, ValueError, KeyError, TypeError, AttributeError, RecursionError) as erro:
        raise MapaInvalido from erro
    if not certo:
        raise MapaInvalido
    return mapa


def conferir(nome: str, item: dict, validade: int, hoje: date) -> list[dict]:
    atual, problema = None, None
    notas, seguranca = item.get("notas"), item.get("seguranca")
    if not (endereco_oficial(notas) and endereco_oficial(seguranca)):
        problema, notas, seguranca = "endereço fora da lista oficial", None, None
    elif item["tipo"] != "manual":
        try:
            atual = versao_atual(item["tipo"], item.get("nome"))
        except Falha as erro:
            problema = str(erro)
    linhas = []
    for guia, coberta in item["guias"].items():
        motivos, falha = [], problema
        try:
            dia, linha_guia = cabecalho(guia)
            # Subir o número no mapa sem mexer no guia seria dar por lido o que ninguém leu
            if item["tipo"] != "manual" and not cita(linha_guia, coberta, item.get("rotulo", "")):
                raise Falha("o mapa e o guia citam versões diferentes")
            if dia > hoje:
                raise Falha("guia com data no futuro")
            idade = (hoje - dia).days
            if idade > validade:
                motivos.append(f"conferido há {idade} dias")
            if atual and ha_linha_nova(coberta, atual):
                motivos.append(f"saiu {atual}")
        except Falha as erro:
            falha = falha or str(erro)
        situacao = "nao_conferido" if falha else "revisar" if motivos else "linha_atual"
        linhas.append({
            "tecnologia": nome, "guia": guia, "coberta": coberta, "atual": atual, "situacao": situacao,
            "motivo": falha or ", ".join(motivos) or ("só pela data" if item["tipo"] == "manual" else ""),
            "notas": notas, "seguranca": seguranca,
        })
    return linhas


class Leitor(argparse.ArgumentParser):
    def error(self, message: str):
        self.exit(3, f"Erro de uso: {message}\n")


def main(argumentos: list[str] | None = None) -> int:
    leitor = Leitor(description="Confere os guias contra as fontes oficiais. Só lê.")
    leitor.add_argument("--so", help="tecnologias separadas por vírgula")
    leitor.add_argument("--json", action="store_true")
    opcoes = leitor.parse_args(argumentos)

    try:
        mapa = ler_mapa()
    except MapaInvalido:
        print("guides/fontes.json está ausente, quebrado ou fora do formato.", file=sys.stderr)
        return 3
    itens = mapa["tecnologias"]
    if opcoes.so is not None:
        # Aceita o nome da tecnologia ou do arquivo do guia, como docker
        nomes = {n: {n, *(Path(g).stem for g in i["guias"])} for n, i in itens.items()}
        pedidas = {p.strip() for p in opcoes.so.split(",") if p.strip()}
        conhecidas = set().union(*nomes.values())
        if not pedidas or pedidas - conhecidas:
            fora = ", ".join(sorted(repr(p) for p in pedidas - conhecidas)) or "nada foi pedido"
            print(f"Sem guia no mapa: {fora}. Conhecidas: {', '.join(sorted(conhecidas))}", file=sys.stderr)
            return 3
        itens = {n: i for n, i in itens.items() if nomes[n] & pedidas}

    hoje = date.today()
    with ThreadPoolExecutor(8) as grupo:
        partes = grupo.map(lambda par: conferir(*par, mapa["validade_dias"], hoje), itens.items())
        linhas = [linha for parte in partes for linha in parte]

    if opcoes.json:
        print(json.dumps(linhas, ensure_ascii=False, indent=2))
    else:
        rotulo = {"revisar": "REVISAR", "nao_conferido": "NÃO CONFERIDO", "linha_atual": "linha atual"}
        for linha in sorted(linhas, key=lambda l: (list(rotulo).index(l["situacao"]), l["guia"])):
            print(f"{rotulo[linha['situacao']]:<14}{linha['guia']:<38}cobre {linha['coberta']:<9}{linha['motivo']}")
        total = {s: sum(l["situacao"] == s for l in linhas) for s in rotulo}
        print(f"\n{total['revisar']} para revisar, {total['nao_conferido']} não conferidos, {total['linha_atual']} na linha atual.")
        print("Linha atual não prova correção segura. Veja a versão mínima e os avisos de cada guia.")
    situacoes = {linha["situacao"] for linha in linhas}
    return 2 if "nao_conferido" in situacoes else 1 if "revisar" in situacoes else 0


if __name__ == "__main__":
    for saida in (sys.stdout, sys.stderr):
        saida.reconfigure(encoding="utf-8")
    sys.exit(main())
