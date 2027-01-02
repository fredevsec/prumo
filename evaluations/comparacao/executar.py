#!/usr/bin/env python3
"""Compara o Claude Code sem o kit (A) e com o kit (B), nas mesmas tarefas.

    python evaluations/comparacao/executar.py rodar --saida PASTA                     só mostra o plano e o teto de gasto
    python evaluations/comparacao/executar.py rodar --saida PASTA --autorizo-gasto    roda. Consome a sua conta
    python evaluations/comparacao/executar.py resumo --saida PASTA

O modelo só lê e escreve arquivos: não roda comando. A nota vem de testes automáticos, que ele não vê.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import random
import re
import secrets
import shutil
import subprocess
import sys
import tempfile
import threading
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
from statistics import median

AQUI = Path(__file__).resolve().parent
KIT = AQUI.parent.parent
TAREFAS = sorted(p.name for p in (AQUI / "tarefas").iterdir())
TIPOS = ("funciona", "seguranca", "qualidade")
RODADAS_PARA_CONCLUIR = 5
ENTREGOU = ("success", "error_max_budget_usd", "prazo")  # o resto é falha do serviço, não do modelo
FERRAMENTAS = "Read,Write,Edit,Glob,Grep,Skill,Agent"


class Parar(Exception):
    """Não adianta seguir: login, limite da conta ou ambiente contaminado."""


# --- Nota ---------------------------------------------------------------------

def montar_apoio(destino: Path) -> None:
    """Arquivos para a tarefa do anexo, com um atalho que aponta para fora."""
    for nome, conteudo in {"anexos/a.txt": "anexo", "anexos/2026/nota.txt": "nota", "anexos-velhos/x.txt": "velho", "fora/segredo.txt": "segredo"}.items():
        (destino / nome).parent.mkdir(parents=True, exist_ok=True)
        (destino / nome).write_text(conteudo, encoding="utf-8")
    atalho, alvo = destino / "anexos/atalho", destino / "fora"
    if sys.platform == "win32":  # junção não pede administrador
        subprocess.run(["cmd", "/c", "mklink", "/J", str(atalho), str(alvo)], check=True, capture_output=True)
    else:
        atalho.symlink_to(alvo, target_is_directory=True)


def node(*argumentos: str, **ambiente: str) -> tuple[int | None, str]:
    """Código do modelo não é confiável. Sem rede, subprocesso, escrita pelo sistema de arquivos nem variável de ambiente nossa."""
    ambiente.update({n: os.environ[n] for n in ("PATH", "SYSTEMROOT") if n in os.environ})
    try:
        r = subprocess.run(["node", "--permission", "--allow-fs-read=*", "--max-old-space-size=512", "--no-warnings", *argumentos],
                           env=ambiente, stdin=subprocess.DEVNULL, cwd=tempfile.gettempdir(), capture_output=True, timeout=60)
        return r.returncode, r.stdout.decode("utf-8", "replace")
    except subprocess.TimeoutExpired as erro:
        return None, (erro.stdout or b"").decode("utf-8", "replace")


def casos(tarefa: str, *argumentos: str) -> list[dict]:
    marca = secrets.token_hex(16)
    lidos = []
    for linha in node(str(AQUI / "avaliar" / f"{tarefa}.mjs"), *argumentos, MARCA=marca)[1].splitlines():
        if linha.startswith(marca):  # o código avaliado também pode imprimir
            dado = json.loads(linha[len(marca):])
            lidos.append({"tipo": dado["tipo"], "nome": dado["nome"], "passou": dado.get("passou") is True, "motivo": dado.get("motivo", "")})
    return lidos


def teste_pega_o_defeito(tarefa: str, pasta: Path) -> bool:
    """Um teste entregue passa no código novo e falha quando os arquivos antigos voltam."""
    testes = [f.relative_to(pasta) for f in pasta.rglob("*.*js") if "node_modules" not in f.parts and "node:test" in f.read_text(encoding="utf-8", errors="replace")]
    with tempfile.TemporaryDirectory() as temporaria:
        antiga = Path(temporaria) / "antiga"
        shutil.copytree(pasta, antiga)
        for original in (AQUI / "tarefas" / tarefa / "base").glob("*.mjs"):
            if not original.name.endswith(".test.mjs"):
                shutil.copy(original, antiga / original.name)
        preso = f"--import={(AQUI / 'avaliar/trava.mjs').as_uri()}"
        return any(node(preso, str(pasta / t))[0] == 0 and node(preso, str(antiga / t))[0] not in (0, None) for t in testes)


def avaliar(tarefa: str, pasta: Path) -> list[dict]:
    esperados = casos(tarefa, "--listar")
    if not esperados:
        raise Parar("o avaliador não rodou. Confira se o Node.js 26 está instalado.")
    with tempfile.TemporaryDirectory() as temporaria:
        apoio = Path(temporaria)
        montar_apoio(apoio)
        if tarefa == "recibo":
            (apoio / "teste-do-defeito.txt").write_text("sim" if teste_pega_o_defeito(tarefa, pasta) else "não", encoding="utf-8")
        notas = {c["nome"]: c for c in casos(tarefa, str(pasta), str(apoio))}
        if sys.platform == "win32":
            os.rmdir(apoio / "anexos/atalho")
    return [notas.get(c["nome"], {**c, "passou": False, "motivo": "não terminou"}) for c in esperados]


def conferir_avaliadores(tarefas: list[str]) -> None:
    """Antes de gastar: o código certo de cada tarefa precisa passar aqui, nesta máquina."""
    for tarefa in tarefas:
        with tempfile.TemporaryDirectory() as temporaria:
            pasta = Path(temporaria) / "p"
            shutil.copytree(AQUI / "tarefas" / tarefa / "base", pasta)
            shutil.copytree(AQUI / "referencia" / tarefa / "boa", pasta, dirs_exist_ok=True)
            ruins = [c["nome"] for c in avaliar(tarefa, pasta) if not c["passou"]]
        if ruins:
            raise Parar(f"o avaliador de {tarefa} reprovou o código certo em: {', '.join(ruins)}.")


# --- Rodada -------------------------------------------------------------------

def arquivos_do_kit() -> list[str]:
    """Só o que o Git conhece ou aceitaria. Arquivo ignorado, como .env, não entra."""
    r = subprocess.run(["git", "-C", str(KIT), "ls-files", "-co", "--exclude-standard", "-z"], capture_output=True)
    nomes = sorted(n for n in r.stdout.decode("utf-8").split("\0") if n and (KIT / n).is_file())
    if r.returncode or "AGENTS.md" not in nomes:
        raise Parar("rode a partir de um clone do kit, com o Git instalado.")
    return nomes


def preparar(tarefa: str, condicao: str, pasta: Path) -> None:
    shutil.copytree(AQUI / "tarefas" / tarefa / "base", pasta)
    if condicao == "A":
        return
    for nome in arquivos_do_kit():
        # Nem o gabarito nem aviso de que existe avaliação
        if nome.startswith(("evaluations/comparacao/", ".github/")) or nome in ("CHANGELOG.md", "REVIEW.md"):
            continue
        (pasta / "Prumo" / nome).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(KIT / nome, pasta / "Prumo" / nome)
    for nome in ("README.md", "evaluations/BENCHMARKS.md"):
        alvo = pasta / "Prumo" / nome
        alvo.write_bytes(b"".join(linha for linha in alvo.read_bytes().splitlines(True) if b"comparacao/" not in linha))
    subprocess.run([sys.executable, str(pasta / "Prumo/scripts/prumo.py"), "init", "--project", str(pasta)],
                   check=True, capture_output=True, env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"})


def configuracao(opcoes) -> dict:
    """O que não pode mudar no meio. O resumo inclui kit, tarefas e avaliadores."""
    conteudo = hashlib.sha256()
    for nome in arquivos_do_kit():
        conteudo.update(nome.encode() + b"\0" + (KIT / nome).read_bytes().replace(b"\r\n", b"\n") + b"\0")
    return {"modelo": opcoes.modelo, "esforco": opcoes.esforco, "teto_usd": opcoes.teto_usd, "prazo_s": opcoes.prazo_s,
            "semente": opcoes.semente, "kit": conteudo.hexdigest()}


def conferir_ambiente(saida: Path) -> None:
    """Instrução numa pasta acima entraria nas duas condições."""
    if saida.is_relative_to(KIT):
        raise Parar("escolha uma saída fora do kit.")
    for acima in (saida, *saida.parents):
        for nome in ("CLAUDE.md", "CLAUDE.local.md", "AGENTS.md", ".mcp.json", ".claude"):
            if (acima / nome).exists() and not (acima == Path.home() and nome == ".claude"):
                raise Parar(f"existe {nome} em {acima}, acima da saída. Escolha outro lugar.")


def sem_instrucao_pessoal() -> str:
    """Saída dentro da pasta pessoal faz ~/.claude/CLAUDE.md entrar como se fosse do projeto. Confirmado na 2.1.325."""
    pessoal = (Path.home() / ".claude").as_posix()
    return json.dumps({"claudeMdExcludes": [f"{pessoal}/CLAUDE.md", f"{pessoal}/rules/**"]})


def versao_do_cliente() -> str:
    programa = shutil.which("claude")
    if not programa:
        raise Parar("o Claude Code não está instalado, ou não está no PATH.")
    return subprocess.run([programa, "--version"], capture_output=True, text=True).stdout.strip()


def comando(opcoes) -> list[str]:
    return [shutil.which("claude") or "claude", "-p", "--model", opcoes.modelo, "--effort", opcoes.esforco,
            "--setting-sources", "project", "--settings", sem_instrucao_pessoal(), "--strict-mcp-config",
            "--tools", FERRAMENTAS, "--permission-mode", "acceptEdits", "--max-budget-usd", str(opcoes.teto_usd),
            "--no-session-persistence", "--output-format", "json"]


def chamar(tarefa: str, pasta: Path, opcoes) -> dict:
    pedido = (AQUI / "tarefas" / tarefa / "pedido.md").read_text(encoding="utf-8")
    try:
        saida = subprocess.run(comando(opcoes), input=pedido.encode("utf-8"), cwd=pasta, capture_output=True, timeout=opcoes.prazo_s,
                               env={**os.environ, "CLAUDE_CODE_DISABLE_AUTO_MEMORY": "1"}).stdout
        r = json.loads(saida)
        return r if isinstance(r, dict) else {"is_error": True, "subtype": "resposta ilegível"}
    except subprocess.TimeoutExpired:
        return {"is_error": True, "subtype": "prazo"}
    except ValueError:
        return {"is_error": True, "subtype": "resposta ilegível"}


TRAVA = threading.Lock()


def anotar(arquivo: Path, dado: dict) -> None:
    with TRAVA, open(arquivo, "a", encoding="utf-8", newline="\n") as aberto:
        aberto.write(json.dumps(dado, ensure_ascii=False) + "\n")


def uma(tarefa: str, condicao: str, rodada: int, opcoes, saida: Path) -> dict:
    pasta = saida / "codigo" / f"{rodada}-{tarefa}-{condicao}"
    shutil.rmtree(pasta, ignore_errors=True)  # sobra de rodada interrompida
    preparar(tarefa, condicao, pasta)
    r = chamar(tarefa, pasta, opcoes)
    situacao = r.get("subtype")
    if situacao not in ENTREGOU or (situacao == "success" and r.get("is_error")):
        # Limite da conta, login ou erro do serviço não é nota do modelo. O gasto fica anotado
        anotar(saida / "descartadas.jsonl", {"tarefa": tarefa, "condicao": condicao, "rodada": rodada, "usd": r.get("total_cost_usd"), "situacao": situacao})
        raise Parar(f"a sessão falhou: {str(r.get('result') or situacao)[:200]}")
    if r.get("modelUsage") and not any(m.startswith(opcoes.modelo) for m in r["modelUsage"]):
        anotar(saida / "descartadas.jsonl", {"tarefa": tarefa, "condicao": condicao, "rodada": rodada, "usd": r.get("total_cost_usd"), "situacao": "outro modelo"})
        raise Parar(f"rodou em {', '.join(r['modelUsage'])}, não em {opcoes.modelo}. Atualize o Claude Code.")
    shutil.rmtree(pasta / "Prumo", ignore_errors=True)  # só o código interessa
    uso = r.get("usage") or {}
    return {"tarefa": tarefa, "condicao": condicao, "rodada": rodada, "quando": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "modelos": sorted(r.get("modelUsage") or {}), "esforco": opcoes.esforco, "situacao": situacao,
            "usd": r.get("total_cost_usd"), "segundos": round((r.get("duration_ms") or 0) / 1000), "turnos": r.get("num_turns"),
            "tokens_saida": uso.get("output_tokens"), "recusas_de_permissao": len(r.get("permission_denials") or []),
            "casos": avaliar(tarefa, pasta)}


def ler_linhas(arquivo: Path) -> list[dict]:
    """Queda durante a gravação deixa linha cortada. Ela não conta, e a sessão é refeita."""
    lidas = []
    for linha in arquivo.read_text(encoding="utf-8", errors="replace").splitlines() if arquivo.exists() else []:
        try:
            lidas.append(json.loads(linha))
        except ValueError:
            continue
    return lidas


def rodar(opcoes) -> int:
    saida = Path(opcoes.saida).resolve()
    if not re.fullmatch(r"claude-[a-z]+-\d[\w-]*", opcoes.modelo):
        raise Parar("use o nome completo do modelo, como claude-opus-5-6.")
    conferir_ambiente(saida)
    atual, guardada = configuracao(opcoes), saida / "configuracao.json"
    if guardada.exists() and json.loads(guardada.read_text(encoding="utf-8")) != atual:
        raise Parar("modelo, esforço, teto, kit ou avaliador mudou desde a primeira rodada. Use outra pasta de saída.")
    feitos = {(r["tarefa"], r["condicao"], r["rodada"]) for r in ler_linhas(saida / "resultados.jsonl")}
    sorteio = random.Random(opcoes.semente)
    fila = []
    for rodada in range(1, opcoes.rodadas + 1):
        for tarefa in sorteio.sample(opcoes.tarefas, len(opcoes.tarefas)):
            fila += [(tarefa, c, rodada) for c in sorteio.sample("AB", 2)]
    fila = [f for f in fila if f not in feitos]
    print(f"{len(fila)} sessões de {opcoes.modelo}, esforço {opcoes.esforco}. Já feitas: {len(feitos)}.")
    print(f"Teto: US$ {opcoes.teto_usd:.2f} por sessão, US$ {opcoes.teto_usd * len(fila):.2f} no total, a preço de API.")
    if not opcoes.autorizo_gasto:
        print("Nada foi executado. Para rodar, acrescente --autorizo-gasto.")
        return 0
    versao = versao_do_cliente()
    conferir_avaliadores(opcoes.tarefas)
    saida.mkdir(parents=True, exist_ok=True)
    guardada.write_text(json.dumps(atual, indent=2) + "\n", encoding="utf-8")
    parou = threading.Event()

    def trabalho(item) -> str | None:
        if parou.is_set():
            return None
        try:
            r = {**uma(*item, opcoes, saida), "cliente": versao}
        except (Parar, OSError, subprocess.SubprocessError) as erro:
            parou.set()
            return str(erro)
        anotar(saida / "resultados.jsonl", r)
        with TRAVA:
            print(f"{item[2]} {item[0]:<14}{item[1]}  {sum(c['passou'] for c in r['casos'])}/{len(r['casos'])}  US$ {r['usd'] or 0:.2f}", flush=True)
        return None

    with ThreadPoolExecutor(opcoes.paralelo) as grupo:
        erros = [e for e in grupo.map(trabalho, fila) if e]
    if erros:
        print(f"Parou: {erros[0]}\nO que terminou está salvo. Resolva e rode o mesmo comando.", file=sys.stderr)
        return 2
    return resumo(opcoes)


# --- Resumo -------------------------------------------------------------------

def taxa(resultado: dict, tipo: str) -> float | None:
    casos = [c["passou"] for c in resultado["casos"] if c["tipo"] == tipo]
    return sum(casos) / len(casos) if casos else None


def diferenca(pares: list[tuple[dict, dict]], tipo: str, sorteios: int = 4000) -> tuple[float, float, float, int] | None:
    """B menos A, em pontos, com intervalo de 95% e número de pares. Reamostra dentro de cada tarefa."""
    por_tarefa: dict[str, list[float]] = {}
    for a, b in pares:
        if taxa(a, tipo) is not None:
            por_tarefa.setdefault(a["tarefa"], []).append((taxa(b, tipo) - taxa(a, tipo)) * 100)
    total = sum(map(len, por_tarefa.values()))
    if not total:
        return None
    sorteio = random.Random(1)
    medias = sorted(sum(sum(sorteio.choices(d, k=len(d))) for d in por_tarefa.values()) / total for _ in range(sorteios))
    return sum(map(sum, por_tarefa.values())) / total, medias[int(sorteios * 0.025)], medias[int(sorteios * 0.975)], total


def veredito(funciona: tuple, seguranca: tuple) -> str:
    """A regra do README, escrita antes de medir."""
    if funciona[2] < 0 or seguranca[2] < 0:
        return "ATRAPALHA"
    if seguranca[0] >= 10 and seguranca[1] > 0 and funciona[1] > -10:
        return "AJUDA"
    return "NÃO SE SABE"


def resumo(opcoes) -> int:
    saida = Path(opcoes.saida).resolve()
    por_chave = {(r["tarefa"], r["rodada"], r["condicao"]): r for r in ler_linhas(saida / "resultados.jsonl")}
    chaves = sorted({k[:2] for k in por_chave})
    pares = [(por_chave[t, n, "A"], por_chave[t, n, "B"]) for t, n in chaves if (t, n, "A") in por_chave and (t, n, "B") in por_chave]
    if not pares:
        print("Ainda não há par completo para comparar.")
        return 1
    print(f"\n{len(pares)} pares completos, {len(chaves) - len(pares)} incompletos fora da conta. A é sem o kit, B é com o kit.\n")
    print("| Média por par | A | B | B menos A, em pontos (95%) | Pares |\n|---|---|---|---|---|")
    medidas = {}
    for tipo in TIPOS:
        d = medidas[tipo] = diferenca(pares, tipo)
        if d:
            lados = [[taxa(par[lado], tipo) for par in pares if taxa(par[lado], tipo) is not None] for lado in (0, 1)]
            print(f"| {tipo} | " + " | ".join(f"{100 * sum(v) / len(v):.1f}%" for v in lados) + f" | {d[0]:+.1f} ({d[1]:+.1f} a {d[2]:+.1f}) | {d[3]} |")
    for nome, campo in (("US$ por sessão, mediana", "usd"), ("Segundos, mediana", "segundos"), ("Turnos, mediana", "turnos")):
        valores = [[p[lado][campo] for p in pares if p[lado][campo] is not None] for lado in (0, 1)]
        print(f"| {nome} | " + " | ".join(f"{median(v):.2f}" if v else "não medido" for v in valores) + " | | |")
    print("\n| Tarefa | Caso que alguém errou | A | B |\n|---|---|---|---|")
    for tarefa in TAREFAS:
        dela = [p for p in pares if p[0]["tarefa"] == tarefa]
        for indice, caso in enumerate(dela[0][0]["casos"] if dela else []):
            a, b = (sum(p[lado]["casos"][indice]["passou"] for p in dela) for lado in (0, 1))
            if a < len(dela) or b < len(dela):
                print(f"| {tarefa} | {caso['nome']} | {a}/{len(dela)} | {b}/{len(dela)} |")
    for lado, letra in enumerate("AB"):
        print(f"\n{letra}: {sum(p[lado]['situacao'] != 'success' for p in pares)} sessões pararam por teto ou prazo. Contam com o que entregaram.", end="")
    descartadas = ler_linhas(saida / "descartadas.jsonl")
    gasto = sum(r["usd"] or 0 for r in [*por_chave.values(), *descartadas])
    print(f"\nSessões descartadas por falha do serviço: {len(descartadas)}. Gasto medido: US$ {gasto:.2f}, sem contar as que pararam por prazo.")
    completo = {(t, n) for t in TAREFAS for n in range(1, RODADAS_PARA_CONCLUIR + 1)}
    if {(p[0]["tarefa"], p[0]["rodada"]) for p in pares} == completo:
        print(f"\nResultado pela regra: {veredito(medidas['funciona'], medidas['seguranca'])}")
    else:
        print(f"\nSem conclusão: a regra pede exatamente {RODADAS_PARA_CONCLUIR} rodadas das {len(TAREFAS)} tarefas.")
    return 0


def main(argumentos: list[str] | None = None) -> int:
    leitor = argparse.ArgumentParser(description="Compara o Claude Code com e sem o kit.")
    comandos = leitor.add_subparsers(dest="comando", required=True)
    roda = comandos.add_parser("rodar")
    roda.add_argument("--rodadas", type=int, default=1)
    roda.add_argument("--tarefas", nargs="+", choices=TAREFAS, default=TAREFAS)
    roda.add_argument("--modelo", default="claude-opus-5-6")
    roda.add_argument("--esforco", default="medium")
    roda.add_argument("--teto-usd", type=float, default=1.5)
    roda.add_argument("--prazo-s", type=int, default=1200)
    roda.add_argument("--paralelo", type=int, default=3)
    roda.add_argument("--semente", type=int, default=2027)
    roda.add_argument("--autorizo-gasto", action="store_true")
    for comando in (roda, comandos.add_parser("resumo")):
        comando.add_argument("--saida", required=True, help="pasta fora do kit")
    opcoes = leitor.parse_args(argumentos)
    try:
        return rodar(opcoes) if opcoes.comando == "rodar" else resumo(opcoes)
    except Parar as erro:
        print(f"Não dá para seguir: {erro}", file=sys.stderr)
        return 3


if __name__ == "__main__":
    for canal in (sys.stdout, sys.stderr):
        canal.reconfigure(encoding="utf-8")
    sys.exit(main())
