#!/usr/bin/env python3
"""Liga o kit a um projeto quando ele fica numa subpasta. Não usa rede nem credencial.

    python Prumo/scripts/prumo.py init --project . --dry-run   mostra o que faria, sem gravar
    python Prumo/scripts/prumo.py init --project .             liga. Repita depois de trocar a pasta do kit
    python Prumo/scripts/prumo.py check --project .            confere se algo mudou ou ficou velho

No Windows, py -3. No macOS e no Linux, python3.
Saída: 0 certo, 1 há conflito ou diferença, 2 falha ao ler ou gravar, 3 erro de uso.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
import tempfile
from pathlib import Path
from typing import NamedTuple

KIT = Path(__file__).resolve().parent.parent
MANIFESTO = ".prumo/manifest.json"
AJUSTES = ".claude/settings.json"
INICIO, FIM = "<!-- prumo:inicio -->", "<!-- prumo:fim -->"
# Limite padrão do Codex para a soma dos AGENTS.md
LIMITE_CODEX = 32 * 1024


class Uso(Exception):
    """Pedido que não dá para atender. Nada foi gravado."""


class Falha(Exception):
    """A gravação parou no meio. Guarda o que não deu para desfazer."""

    def __init__(self, motivo: str, pendentes: list[str]):
        super().__init__(motivo)
        self.pendentes = pendentes


class Passo(NamedTuple):
    arquivo: str
    acao: str
    conteudo: str | None  # None é conflito, e a ação traz o motivo
    lido: bytes | None = None  # o que havia no plano, para notar mudança até a gravação


def texto(caminho: Path) -> str:
    return caminho.read_text(encoding="utf-8").replace("\r\n", "\n")


def resumo(conteudo: str) -> str:
    """Espera o texto com fim de linha normalizado, porque o Git troca isso sozinho no Windows."""
    return hashlib.sha256(conteudo.encode()).hexdigest()


def versao() -> str:
    achado = re.search(r"^# .* · v([0-9.]+)$", texto(KIT / "AGENTS.md"), re.M)
    if not achado:
        raise Uso("o AGENTS.md do kit está sem versão. Baixe o kit de novo.")
    return achado[1]


def conferir_kit() -> None:
    """Pasta oculta some fácil numa cópia. Kit pela metade não pode parecer completo."""
    faltam = [f for f in ("AGENTS.md", "guides/OPUS-CLAUDECODE.md", ".claude/settings.json", ".claude/rules/securecode/dados.md") if not (KIT / f).is_file()]
    faltam += [f for f in (".claude/skills/*/SKILL.md", ".claude/agents/*.md") if not any(KIT.glob(f))]
    if faltam:
        raise Uso(f"a cópia do kit está incompleta. Falta {', '.join(faltam)}. Copie de novo, com as pastas ocultas.")


# --- O que é gerado -----------------------------------------------------------

def no_kit(conteudo: str, kit: str) -> str:
    """Aponta os caminhos do kit para a subpasta. docs/ continua sendo do projeto."""
    if not kit:
        return conteudo
    return re.sub(r"(?<![\w./-])(guides/|profiles/|scripts/|examples/|evaluations/|\.claude/|README\.md)", rf"{kit}/\1", conteudo)


def partes(arquivo: Path) -> tuple[dict[str, str], str]:
    """Separa o cabeçalho simples, de uma linha por campo, do corpo."""
    achado = re.fullmatch(r"---\n(.*?)\n---\n(.*)", texto(arquivo), re.S)
    if not achado:
        raise Uso(f"cabeçalho inválido no kit: {arquivo.name}")
    return dict(linha.split(": ", 1) for linha in achado[1].split("\n")), achado[2].strip()


def skills(kit: str, destino: str) -> dict[str, str]:
    """Adaptador fino: o procedimento continua num lugar só."""
    saida = {}
    for origem in sorted((KIT / ".claude/skills").glob("*/SKILL.md")):
        campos, _ = partes(origem)
        nome = origem.parent.name
        alvo = no_kit(f".claude/skills/{nome}/SKILL.md", kit)
        onde = (f"\n\nOs caminhos `guides/`, `profiles/`, `scripts/` e `.claude/` citados lá ficam dentro de `{kit}/`. "
                f"`docs/` é deste projeto. Não edite `{kit}/`: a mudança se perde na próxima atualização. "
                "Se um guia precisar mudar, mostre a proposta para a pessoa levar ao kit original.") if kit else ""
        saida[f"{destino}/{nome}/SKILL.md"] = (
            f"---\nname: {campos['name']}\ndescription: {campos['description']}\n---\n\n"
            f"Leia `{alvo}` por inteiro e siga.{onde}\n")
    return saida


def codex(kit: str) -> dict[str, str]:
    """O agente do Codex herda a permissão da sessão. Não há campo aqui que o prenda em só leitura."""
    saida = skills(kit, ".agents/skills")
    for origem in sorted((KIT / ".claude/agents").glob("*.md")):
        campos, corpo = partes(origem)
        corpo = no_kit(corpo, kit)
        if "'''" in corpo:
            raise Uso(f"o agente {origem.name} não cabe no formato do Codex")
        saida[f".codex/agents/{origem.stem}.toml"] = (
            f"name = {json.dumps(campos['name'], ensure_ascii=False)}\n"
            f"description = {json.dumps(campos['description'], ensure_ascii=False)}\n"
            f"developer_instructions = '''\n{corpo}\n'''\n")
    return saida


def arquivos(kit: str) -> dict[str, str]:
    """Arquivos só do kit, que ele cria e atualiza por inteiro."""
    saida = codex(kit) | skills(kit, ".claude/skills")
    for origem in sorted((KIT / ".claude/rules").rglob("*.md")):
        saida[f".claude/rules/prumo/{origem.relative_to(KIT / '.claude/rules').as_posix()}"] = no_kit(texto(origem), kit)
    for origem in sorted((KIT / ".claude/agents").glob("*.md")):
        saida[f".claude/agents/{origem.name}"] = no_kit(texto(origem), kit)
    return saida


def secoes(kit: str) -> dict[str, str]:
    """Trechos dentro de arquivos que também podem ser da pessoa."""
    aviso = (f"O kit fica em `{kit}/` e não se edita. `docs/` é deste projeto: se o arquivo pedido ainda não existe, "
             f"copie o modelo de `{kit}/docs/` e preencha a cópia. Nos arquivos do kit, "
             f"`guides/`, `profiles/`, `scripts/`, `evaluations/` e as regras e skills do kit ficam dentro de `{kit}/`. "
             "Configuração, trava e regra novas vão em `.claude/` da raiz do projeto, onde valem. Instrução deste projeto fora deste trecho prevalece "
             "em estilo e processo, nunca para afrouxar segurança ou autorização.")
    titulo, resto = no_kit(texto(KIT / "AGENTS.md"), kit).strip().split("\n", 1)
    return {
        "AGENTS.md": f"{titulo}\n\n{aviso}\n{resto}",
        "CLAUDE.md": f"@AGENTS.md\n@{kit}/guides/OPUS-CLAUDECODE.md",
    }


# --- Onde pode gravar ---------------------------------------------------------

def abrir_projeto(pedido: str) -> tuple[Path, str]:
    """Devolve a raiz do projeto e o caminho do kit dentro dela."""
    try:
        projeto = Path(pedido).resolve(strict=True)
    except (OSError, RuntimeError, ValueError) as erro:
        raise Uso("a pasta do projeto não existe.") from erro
    if not projeto.is_dir():
        raise Uso("o projeto precisa ser uma pasta.")
    if projeto == KIT:
        return projeto, ""
    if projeto == Path(projeto.anchor) or projeto == Path.home().resolve():
        raise Uso("essa é a raiz do disco ou a sua pasta pessoal. Aponte para a pasta do projeto.")
    if not KIT.is_relative_to(projeto):
        raise Uso("o kit precisa estar dentro da pasta do projeto.")
    kit = KIT.relative_to(projeto).as_posix()
    if not re.fullmatch(r"[A-Za-z0-9._-]+(/[A-Za-z0-9._-]+)*", kit):
        raise Uso("use só letras sem acento, números, ponto, hífen e sublinhado no nome da pasta do kit. Exemplo: Prumo.")
    # claudeMdExcludes compara pelo fim do caminho: com nomes iguais, excluiria também as instruções da raiz
    if f"/{projeto.as_posix()}".casefold().endswith(f"/{kit}".casefold()):
        raise Uso("a pasta do projeto e a do kit têm o mesmo nome. Troque o nome de uma delas, por exemplo para kit-prumo.")
    return projeto, kit


def impedimento(projeto: Path, relativo: str) -> str | None:
    """Atalho, caixa diferente e pasta no lugar de arquivo impedem gravar."""
    atual = projeto
    nomes = relativo.split("/")
    for posicao, nome in enumerate(nomes):
        if not atual.is_dir():
            return None
        iguais = [n for n in os.listdir(atual) if n.casefold() == nome.casefold()]
        if not iguais:
            return None
        if iguais != [nome]:
            return f"já existe {iguais[0]}, com outra caixa"
        atual = atual / nome
        # Junção do Windows não aparece em is_symlink, mas muda o endereço real
        if atual.is_symlink() or atual.resolve() != projeto.joinpath(*nomes[:posicao + 1]):
            return "é um atalho para outro lugar"
        if posicao < len(nomes) - 1 and not atual.is_dir():
            return "há um arquivo no lugar da pasta"
    return None if atual.is_file() else "há uma pasta com esse nome"


def ler_manifesto(projeto: Path) -> dict[str, str]:
    caminho = projeto / MANIFESTO
    if impedimento(projeto, MANIFESTO):
        raise Uso(f"{MANIFESTO} não pode ser usado: {impedimento(projeto, MANIFESTO)}.")
    if not caminho.exists():
        return {}
    try:
        dado = json.loads(texto(caminho))
        feitos = dado["arquivos"]
        certo = dado["esquema"] == 1 and all(
            isinstance(v, str) and re.fullmatch(r"[\w.-]+(/[\w.-]+)*", k) and not {".", ".."} & set(k.split("/")) for k, v in feitos.items())
    except (OSError, ValueError, KeyError, TypeError, AttributeError, RecursionError) as erro:
        raise Uso(f"{MANIFESTO} está quebrado. Recupere pelo Git ou apague e rode de novo.") from erro
    if not certo:
        raise Uso(f"{MANIFESTO} é de outra versão do instalador ou foi alterado. Recupere pelo Git.")
    return feitos


# --- Plano --------------------------------------------------------------------

def separar(atual: str) -> tuple[str, str | None, str] | None:
    """Antes, trecho do kit e depois. Trecho None é arquivo sem marcas. Devolve None se as marcas estão quebradas."""
    if INICIO not in atual and FIM not in atual:
        return atual, None, ""
    achado = re.fullmatch(rf"(.*?){INICIO}\r?\n(.*?)\r?\n{FIM}(.*)", atual, re.S)
    if not achado or INICIO in achado[3] or FIM in achado[3] or INICIO in achado[2]:
        return None
    return achado[1], achado[2].replace("\r\n", "\n"), achado[3]


def juntar(atual: str | None, trecho: str, permitido: bool, feito: str | None) -> tuple[str | None, str]:
    """Devolve o arquivo inteiro, mudando só o trecho do kit, ou None e o motivo."""
    fim = "\r\n" if atual and "\r\n" in atual else "\n"
    bloco = f"{INICIO}\n{trecho}\n{FIM}".replace("\n", fim)
    if atual is None:
        return bloco + "\n", "criar"
    lido = separar(atual)
    if lido is None:
        return None, "as marcas do kit estão quebradas. Deixe um início e um fim, ou apague o trecho"
    antes, dentro, depois = lido
    if dentro is None:
        if not permitido:
            return None, "já existe e é seu. Com --juntar, o trecho do kit entra no fim, sem mudar o resto"
        espaco = "" if not atual.strip() else fim if atual.endswith("\n") else fim * 2
        return atual + espaco + bloco + fim, "juntar"
    if dentro == trecho:
        return atual, "igual"
    if feito is None:
        return None, "sem o registro do instalador, não dá para saber se o trecho do kit foi editado. Apague o trecho e use --juntar"
    if resumo(dentro) != feito:
        return None, "o trecho do kit foi editado. Leve a mudança para fora das marcas, apague o trecho e use --juntar"
    return antes + bloco + depois, "atualizar"


def sem_repetir(trecho: str, atual: str | None) -> str:
    """Importação que a pessoa já tem fora do trecho não entra de novo."""
    lido = separar(atual) if atual else None
    fora = lido[0] + "\n" + lido[2] if lido else ""
    # Dentro de bloco de código ou comentário o Claude Code não importa
    fora = re.sub(r"(```|~~~).*?(\1|\Z)|<!--.*?(-->|\Z)", "", fora, flags=re.S)
    dela = {linha.strip() for linha in fora.splitlines()}
    return "\n".join(linha for linha in trecho.split("\n") if linha not in dela)


def planejar(projeto: Path, kit: str, permitido: bool) -> tuple[list[Passo], dict[str, str], list[str]]:
    """O que fazer em cada arquivo, o registro novo e o que o kit não usa mais."""
    feitos, passos, novos = ler_manifesto(projeto), [], {}
    trechos = secoes(kit)
    for relativo, desejado in {**trechos, **arquivos(kit)}.items():
        caminho, lido, atual = projeto / relativo, None, None
        problema = impedimento(projeto, relativo)
        if not problema and caminho.exists():
            try:
                lido = caminho.read_bytes()
                atual = lido.decode("utf-8")
            except (OSError, UnicodeDecodeError):
                problema = "não está em UTF-8 ou não dá para ler"
        if relativo == "CLAUDE.md":
            desejado = sem_repetir(desejado, atual)
        novos[relativo] = resumo(desejado)
        normal = atual.replace("\r\n", "\n") if atual is not None else None
        if problema:
            conteudo, acao = None, problema
        elif relativo in trechos:
            conteudo, acao = juntar(atual, desejado, permitido, feitos.get(relativo))
        elif normal is None:
            conteudo, acao = desejado, "criar"
        elif normal == desejado:
            conteudo, acao = desejado, "igual"
        elif resumo(normal) == feitos.get(relativo):
            conteudo, acao = desejado, "atualizar"
        else:
            conteudo, acao = None, "já existe ou foi editado. Guarde o que for seu em outro nome e apague este"
        if conteudo is not None and acao != "igual" and lido is not None and not os.access(caminho, os.W_OK):
            conteudo, acao = None, "está protegido contra gravação"
        passos.append(Passo(relativo, acao, conteudo, lido))
    sobras = sorted(f for f in feitos if f not in novos and f != AJUSTES and (projeto / f).is_file())
    novos.update({f: feitos[f] for f in sobras})  # continua no registro até a pessoa apagar
    return passos, novos, sobras


def travas(projeto: Path, kit: str, novos: dict[str, str]) -> tuple[Passo | None, list[str]]:
    """As permissões são da pessoa. Só cria, ou atualiza o que o kit criou e ninguém mudou. No resto, avisa o que falta."""
    relativo = AJUSTES
    modelo = json.loads(texto(KIT / relativo))
    # Sem isto, ler um guia em Prumo/ faz o Claude Code carregar de novo o kit, com os caminhos sem ajuste
    modelo["claudeMdExcludes"] = [f"**/{kit}/CLAUDE.md", f"**/{kit}/AGENTS.md", f"**/{kit}/.claude/rules/**"]
    problema = impedimento(projeto, relativo)
    if problema:
        return None, [f"{relativo}: {problema}. As travas do kit não foram conferidas."]
    desejado = json.dumps(modelo, ensure_ascii=False, indent=2) + "\n"
    lido = ler(projeto / relativo)
    if lido is None:
        novos[relativo] = resumo(desejado)
        return Passo(relativo, "criar", desejado), []
    try:
        normal = lido.decode("utf-8").replace("\r\n", "\n")
        if normal == desejado or resumo(normal) == ler_manifesto(projeto).get(relativo):
            novos[relativo] = resumo(desejado)
            return (None if normal == desejado else Passo(relativo, "atualizar", desejado, lido)), []
        atual = json.loads(normal)
        regras = atual.get("permissions", {})
        faltam = [f"{tipo} {regra}" for tipo, lista in modelo["permissions"].items() for regra in lista if regra not in regras.get(tipo, [])]
        faltam += [f"claudeMdExcludes {c}" for c in modelo["claudeMdExcludes"] if c not in atual.get("claudeMdExcludes", [])]
    except (OSError, ValueError, TypeError, AttributeError, RecursionError):
        return None, [f"{relativo}: não deu para ler. As travas do kit não foram conferidas."]
    return None, [f"{relativo} é seu e não foi mudado. Falta do kit: {', '.join(faltam)}"] if faltam else []


def avisos(projeto: Path, kit: str, passos: list[Passo]) -> list[str]:
    saida = []
    if (KIT / ".git").exists():
        saida.append(f"{kit}/.git existe. Apague essa pasta, para o produto não se misturar com o repositório do kit.")
    if (projeto / "AGENTS.override.md").exists():
        saida.append("AGENTS.override.md existe na raiz. No Codex, ele vale no lugar do AGENTS.md.")
    tamanho = next((len(p.conteudo.encode()) for p in passos if p.arquivo == "AGENTS.md" and p.conteudo), 0)
    if tamanho > LIMITE_CODEX:
        saida.append(f"AGENTS.md fica com {tamanho} bytes. O Codex lê 32 KiB por padrão e cortaria o resto.")
    return saida


# --- Gravação -----------------------------------------------------------------

def trocar(caminho: Path, dado: bytes) -> None:
    """Grava ao lado e troca de uma vez. Queda no meio não deixa arquivo pela metade."""
    numero, provisorio = tempfile.mkstemp(dir=caminho.parent, prefix=".prumo-")
    try:
        with os.fdopen(numero, "wb") as arquivo:
            arquivo.write(dado)
        # mkstemp cria só para o dono. Mantém a permissão que o arquivo tinha, ou a comum
        os.chmod(provisorio, caminho.stat().st_mode & 0o777 if caminho.exists() else 0o644)
        os.replace(provisorio, caminho)
    except BaseException:
        try:
            os.chmod(provisorio, 0o600)  # no Windows, somente leitura não se apaga
            os.unlink(provisorio)
        except OSError:
            pass  # o erro que importa é o de cima
        raise


def ler(caminho: Path) -> bytes | None:
    return caminho.read_bytes() if caminho.exists() else None


def desfazer(projeto: Path, antes: list[tuple[Path, bytes | None]], pastas: list[Path]) -> list[str]:
    """Devolve o que não voltou."""
    pendentes = []
    for caminho, dado in reversed(antes):
        try:
            if ler(caminho) == dado:
                continue  # nem chegou a mudar
            if dado is None:
                caminho.unlink()
            else:
                trocar(caminho, dado)
        except OSError:
            pendentes.append(caminho.relative_to(projeto).as_posix())
    for pasta in reversed(pastas):
        try:
            pasta.rmdir()
        except OSError:
            pass  # alguém já pôs outra coisa nela
    return pendentes


def gravar(projeto: Path, mudancas: list[Passo]) -> None:
    """Tudo ou nada: se uma gravação falhar, desfaz as anteriores."""
    antes: list[tuple[Path, bytes | None]] = []
    pastas: list[Path] = []
    try:
        for passo in mudancas:
            problema = impedimento(projeto, passo.arquivo)  # pode ter mudado desde o plano
            caminho = projeto / passo.arquivo
            if not problema and ler(caminho) != passo.lido:
                problema = "mudou enquanto o instalador rodava"
            if problema:
                raise OSError(f"{passo.arquivo}: {problema}")
            for pasta in reversed([p for p in caminho.parents if p.is_relative_to(projeto) and not p.exists()]):
                pasta.mkdir()
                pastas.append(pasta)
            antes.append((caminho, passo.lido))
            trocar(caminho, passo.conteudo.encode("utf-8"))
    except OSError as erro:
        raise Falha(str(erro), desfazer(projeto, antes, pastas)) from erro
    except BaseException:
        desfazer(projeto, antes, pastas)
        raise


def init(projeto: Path, kit: str, permitido: bool, simular: bool) -> int:
    passos, novos, sobras = planejar(projeto, kit, permitido)
    trava, notas = travas(projeto, kit, novos)
    notas += avisos(projeto, kit, passos)
    conflitos = [p for p in passos if p.conteudo is None]
    mudam = [p for p in passos if p.conteudo is not None and p.acao != "igual"] + ([trava] if trava else [])

    for passo in conflitos:
        print(f"CONFLITO  {passo.arquivo}: {passo.acao}.")
    for passo in mudam:
        print(f"{passo.acao:<10}{passo.arquivo}")
    for relativo in sobras:
        print(f"SOBRA     {relativo}: esta versão do kit não usa mais. Apague se não for seu.")
    if sobras:
        print("          Não esperava sobras? Confira se a cópia do kit veio completa antes de apagar.")
    for nota in notas:
        print(f"AVISO     {nota}")
    if conflitos:
        print("\nNada foi gravado. Resolva os conflitos e rode de novo.")
        return 1

    manifesto = json.dumps({"esquema": 1, "versao": versao(), "kit": kit, "arquivos": novos}, ensure_ascii=False, indent=2) + "\n"
    antigo = ler(projeto / MANIFESTO)
    if antigo is None or antigo.decode("utf-8").replace("\r\n", "\n") != manifesto:
        mudam.append(Passo(MANIFESTO, "registrar", manifesto, antigo))
    if simular:
        print(f"\nSimulação: {len(mudam)} arquivos mudariam. Nada foi gravado.")
        return 0
    gravar(projeto, mudam)
    print(f"\nKit v{versao()} ligado. {len(mudam)} arquivos gravados." if mudam else f"\nKit v{versao()} já estava ligado. Nada mudou.")
    if mudam:
        print("Abra uma sessão nova na raiz do projeto e confira o carregamento em "
              f"{kit}/guides/CLIENTS.md. Arquivo no lugar não prova que o assistente leu.")
    return 0


def check(projeto: Path, kit: str) -> int:
    if not ler_manifesto(projeto):
        print("O kit não está ligado a este projeto. Rode init.")
        return 1
    passos, novos, sobras = planejar(projeto, kit, False)
    trava, notas = travas(projeto, kit, novos)
    ruins = 0
    nomes = {"criar": "sumiu", "atualizar": "está velho. Rode init"}
    for passo in passos:
        if passo.acao != "igual":
            ruins += 1
            print(f"DIFERE    {passo.arquivo}: {nomes.get(passo.acao, passo.acao)}.")
    if trava:
        ruins += 1
        print(f"DIFERE    {trava.arquivo}: {nomes[trava.acao]}. Sem ele em dia, as travas do kit podem não valer.")
    for relativo in sobras:
        ruins += 1
        print(f"SOBRA     {relativo}: esta versão do kit não usa mais, e o assistente ainda pode ler. Apague se não for seu.")
    for nota in notas + avisos(projeto, kit, passos):
        print(f"AVISO     {nota}")
    print(f"\n{ruins} diferenças." if ruins else f"\nKit v{versao()} ligado e igual ao original. Isso não prova que o assistente leu.")
    return 1 if ruins else 0


def adaptar() -> int:
    """Para quem mantém o kit: refaz .agents e .codex a partir de .claude."""
    gravar(KIT, [Passo(nome, "criar", conteudo, ler(KIT / nome)) for nome, conteudo in codex("").items()])
    print("Adaptadores do Codex refeitos.")
    return 0


class Leitor(argparse.ArgumentParser):
    def error(self, message: str):
        self.exit(3, f"Erro de uso: {message}\n")


def main(argumentos: list[str] | None = None) -> int:
    leitor = Leitor(description="Liga o kit a um projeto quando ele fica numa subpasta.")
    comandos = leitor.add_subparsers(dest="comando", required=True, parser_class=Leitor)
    ligar = comandos.add_parser("init", help="liga ou atualiza")
    ligar.add_argument("--dry-run", action="store_true", help="mostra sem gravar")
    ligar.add_argument("--juntar", action="store_true", help="acrescenta o trecho do kit ao AGENTS.md e CLAUDE.md que já existem")
    conferir = comandos.add_parser("check", help="confere")
    for comando in (ligar, conferir):
        comando.add_argument("--project", default=".", help="raiz do projeto")
    comandos.add_parser("adaptar", help="só para quem mantém o kit")
    opcoes = leitor.parse_args(argumentos)
    try:
        conferir_kit()
        if opcoes.comando == "adaptar":
            return adaptar()
        projeto, kit = abrir_projeto(opcoes.project)
        if not kit:
            print("O kit já é a raiz deste projeto. Não há o que ligar.")
            return 0
        if opcoes.comando == "check":
            return check(projeto, kit)
        return init(projeto, kit, opcoes.juntar, opcoes.dry_run)
    except Uso as erro:
        print(f"Não dá para seguir: {erro}", file=sys.stderr)
        return 3
    except Falha as erro:
        print(f"\nFalha ao gravar. {erro}", file=sys.stderr)
        print(f"Não deu para desfazer: {', '.join(erro.pendentes)}. Confira esses arquivos." if erro.pendentes
              else "O que tinha sido feito foi desfeito.", file=sys.stderr)
        return 2
    except OSError as erro:
        print(f"Não deu para ler: {erro}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    for saida in (sys.stdout, sys.stderr):
        saida.reconfigure(encoding="utf-8")
    sys.exit(main())
