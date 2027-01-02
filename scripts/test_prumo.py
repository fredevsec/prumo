"""python -m unittest discover scripts"""
import io
import json
import os
import re
import shutil
import subprocess
import sys
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import prumo

ORIGINAL = prumo.KIT


def foto(pasta: Path, fora: str = "Prumo") -> dict:
    return {p.relative_to(pasta).as_posix(): p.read_bytes() for p in pasta.rglob("*") if p.is_file() and fora not in p.relative_to(pasta).parts}


class Base(unittest.TestCase):
    def setUp(self):
        temporaria = TemporaryDirectory()
        self.addCleanup(temporaria.cleanup)
        # Acento e espaço no caminho do projeto são comuns
        self.projeto = Path(temporaria.name).resolve() / "Meu Produção"
        self.kit = self.projeto / "Prumo"
        for parte in (".claude", "AGENTS.md", "guides/OPUS-CLAUDECODE.md"):
            (self.kit / parte).parent.mkdir(parents=True, exist_ok=True)
            copiar = shutil.copytree if (ORIGINAL / parte).is_dir() else shutil.copy
            copiar(ORIGINAL / parte, self.kit / parte)
        troca = patch.object(prumo, "KIT", self.kit)
        troca.start()
        self.addCleanup(troca.stop)

    def rodar(self, *argumentos, projeto=None):
        with redirect_stdout(io.StringIO()) as tela, redirect_stderr(tela):
            try:
                codigo = prumo.main([*argumentos, "--project", str(projeto or self.projeto)])
            except SystemExit as saida:
                codigo = saida.code
        return codigo, tela.getvalue()


class Ligar(Base):
    def test_simular_nao_grava(self):
        codigo, tela = self.rodar("init", "--dry-run")
        self.assertEqual((codigo, foto(self.projeto)), (0, {}))
        self.assertIn("AGENTS.md", tela)
        self.assertEqual([p.name for p in self.projeto.iterdir()], ["Prumo"])

    def test_liga_repete_e_confere(self):
        self.assertEqual(self.rodar("check")[0], 1)
        self.assertEqual(self.rodar("init")[0], 0)
        primeira = foto(self.projeto)
        codigo, tela = self.rodar("init")
        self.assertEqual((codigo, foto(self.projeto)), (0, primeira))
        self.assertIn("Nada mudou", tela)
        self.assertEqual(self.rodar("check")[0], 0)
        manifesto = json.loads(primeira[prumo.MANIFESTO])
        self.assertEqual((manifesto["versao"], manifesto["kit"]), (prumo.versao(), "Prumo"))
        self.assertNotIn(self.projeto.name, primeira[prumo.MANIFESTO].decode(), "caminho da pessoa não entra")

    def test_todo_caminho_citado_existe(self):
        self.rodar("init")
        for nome, dado in foto(self.projeto).items():
            for alvo in re.findall(r"Prumo/[\w./-]*\w", dado.decode()):
                original = ORIGINAL / alvo[len("Prumo/"):]
                self.assertTrue(original.exists(), f"{nome} cita {alvo}")
            if nome != prumo.MANIFESTO:
                self.assertNotRegex(dado.decode(), r"[`(\s](guides|profiles)/\w", nome)

    def test_regra_de_dados_entra_sem_condicao(self):
        self.rodar("init")
        self.assertFalse((self.projeto / ".claude/rules/prumo/securecode/dados.md").read_text(encoding="utf-8").startswith("---"))

    def test_preserva_o_que_e_da_pessoa(self):
        meus = {"AGENTS.md": "# Meu\r\nregra da equipe\r\n".encode(), "CLAUDE.md": b"@AGENTS.md\n", ".env": b"SENHA=ficticia", "docs/SPEC.md": b"preenchido",
                ".claude/settings.json": b'{"permissions": {"deny": ["Read(.env)"]}}', ".git/config": b"[core]", "src/a.py": b"x = 1"}
        for nome, dado in meus.items():
            (self.projeto / nome).parent.mkdir(parents=True, exist_ok=True)
            (self.projeto / nome).write_bytes(dado)
        codigo, tela = self.rodar("init")
        self.assertEqual((codigo, foto(self.projeto)), (1, meus))
        self.assertIn("--juntar", tela)

        codigo, tela = self.rodar("init", "--juntar")
        self.assertEqual(codigo, 0, tela)
        depois = foto(self.projeto)
        for nome in set(meus) - {"AGENTS.md", "CLAUDE.md"}:
            self.assertEqual(depois[nome], meus[nome], nome)
        self.assertTrue(depois["AGENTS.md"].startswith(meus["AGENTS.md"]))
        self.assertNotRegex(depois["AGENTS.md"].decode(), r"(?<!\r)\n", "mantém o fim de linha do arquivo")
        self.assertIn("Read(*.pem)", tela)
        self.assertEqual(self.rodar("init")[0], 0)
        self.assertEqual(foto(self.projeto), depois)

    def test_atualiza_so_o_trecho(self):
        self.rodar("init")
        agentes = self.projeto / "AGENTS.md"
        agentes.write_bytes(b"antes\n" + agentes.read_bytes() + b"depois\n")
        origem = self.kit / "AGENTS.md"
        origem.write_bytes(re.sub(rb"v[0-9.]+\n", b"v9.9\n", origem.read_bytes(), count=1) + b"REGRA-9\n")
        self.assertIn("velho", self.rodar("check")[1])
        self.assertEqual(self.rodar("init")[0], 0)
        novo = agentes.read_text(encoding="utf-8")
        self.assertTrue(novo.startswith("antes\n") and novo.endswith("depois\n"))
        self.assertEqual(novo.count("REGRA-9"), 1)
        self.assertEqual(json.loads((self.projeto / prumo.MANIFESTO).read_text(encoding="utf-8"))["versao"], "9.9")

    def test_edicao_da_pessoa_vira_conflito(self):
        self.rodar("init")
        for nome in ("AGENTS.md", ".claude/rules/prumo/interface.md"):
            with self.subTest(nome):
                caminho = self.projeto / nome
                certo = caminho.read_bytes()
                mexido = certo.replace(b"WCAG", b"MEU").replace(b"Aceite", b"Recuse")
                self.assertNotEqual(certo, mexido)
                caminho.write_bytes(mexido)
                self.assertEqual(self.rodar("check")[0], 1)
                self.assertEqual(self.rodar("init", "--juntar")[0], 1)
                self.assertEqual(caminho.read_bytes(), mexido)
                caminho.write_bytes(certo)

    def test_juntar_nao_mexe_no_resto(self):
        for meu in (b"a\r\nb\n\n\n\nc\n\n\n", b"sem fim de linha", b"\xef\xbb\xbfcom BOM\n", b""):
            with self.subTest(meu):
                (self.projeto / "AGENTS.md").write_bytes(meu)
                self.assertEqual(self.rodar("init", "--juntar")[0], 0)
                self.assertTrue((self.projeto / "AGENTS.md").read_bytes().startswith(meu))
                self.assertEqual(self.rodar("check")[0], 0)

    def test_nao_repete_importacao(self):
        claude = self.projeto / "CLAUDE.md"
        claude.write_bytes(b"@AGENTS.md\n")
        self.assertEqual((self.rodar("init", "--juntar")[0], self.rodar("check")[0]), (0, 0))
        self.assertEqual(claude.read_text(encoding="utf-8").count("@AGENTS.md"), 1)
        claude.write_bytes(claude.read_bytes().replace(b"@AGENTS.md\n", b"", 1))
        self.assertEqual(self.rodar("init")[0], 0)
        self.assertEqual(claude.read_text(encoding="utf-8").count("@AGENTS.md"), 1)

    def test_importacao_so_de_exemplo_nao_conta(self):
        for exemplo in ("```\n@AGENTS.md\n```\n", "<!--\n@AGENTS.md\n-->\n"):
            with self.subTest(exemplo):
                (self.projeto / "CLAUDE.md").write_bytes(exemplo.encode())
                self.assertEqual(self.rodar("init", "--juntar")[0], 0)
                self.assertEqual((self.projeto / "CLAUDE.md").read_text(encoding="utf-8").count("@AGENTS.md"), 2)

    def test_troca_do_nome_da_pasta_do_kit(self):
        self.rodar("init")
        ajustes = self.projeto / ".claude/settings.json"
        novo = self.projeto / "Kit2"
        self.kit.rename(novo)
        with patch.object(prumo, "KIT", novo):
            self.assertEqual(self.rodar("check")[0], 1)
            self.assertEqual(self.rodar("init")[0], 0)
            for nome, dado in foto(self.projeto, "Kit2").items():
                self.assertNotIn(b"Prumo/", dado, nome)
            self.assertEqual(self.rodar("check")[0], 0)
            meu = ajustes.read_bytes().replace(b"Kit2", b"Outro")
            ajustes.write_bytes(meu)
            self.assertIn("é seu", self.rodar("init")[1])
            self.assertEqual(ajustes.read_bytes(), meu)

    def test_sobra_fica_no_registro_ate_apagar(self):
        self.rodar("init")
        regra = self.kit / ".claude/rules/interface.md"
        antiga = regra.read_bytes()
        regra.unlink()
        for _ in range(2):
            codigo, tela = self.rodar("init")
            self.assertEqual(codigo, 0)
            self.assertIn("SOBRA     .claude/rules/prumo/interface.md", tela)
            self.assertEqual(self.rodar("check")[0], 1)
        regra.write_bytes(antiga + b"texto novo\n")
        self.assertEqual(self.rodar("init")[0], 0)
        regra.unlink()
        (self.projeto / ".claude/rules/prumo/interface.md").unlink()
        self.assertEqual((self.rodar("init")[0], self.rodar("check")[0]), (0, 0))

    def test_sem_registro_nao_acusa_edicao(self):
        self.rodar("init")
        (self.projeto / prumo.MANIFESTO).unlink()
        origem = self.kit / "AGENTS.md"
        origem.write_bytes(origem.read_bytes() + b"regra nova\n")
        self.assertIn("sem o registro", self.rodar("init")[1])

    def test_kit_de_dentro_nao_carrega_em_dobro(self):
        self.rodar("init")
        ajustes = json.loads((self.projeto / ".claude/settings.json").read_text(encoding="utf-8"))
        self.assertIn("**/Prumo/CLAUDE.md", ajustes["claudeMdExcludes"])
        self.assertEqual(ajustes["permissions"], json.loads((ORIGINAL / ".claude/settings.json").read_text(encoding="utf-8"))["permissions"])

    def test_fim_de_linha_do_git_nao_e_edicao(self):
        self.rodar("init")
        for caminho in self.projeto.rglob("*.md"):
            if "Prumo" not in caminho.parts:
                caminho.write_bytes(caminho.read_bytes().replace(b"\n", b"\r\n"))
        self.assertEqual(self.rodar("check")[0], 0)

    def test_marcas_quebradas_sao_recusadas(self):
        for ruim in (prumo.INICIO, prumo.FIM, f"{prumo.FIM}\nx\n{prumo.INICIO}", f"{prumo.INICIO}\na\n{prumo.FIM}\n" * 2,
                     f"{prumo.INICIO}\n{prumo.INICIO}\na\n{prumo.FIM}"):
            with self.subTest(ruim):
                (self.projeto / "AGENTS.md").write_text(ruim, encoding="utf-8")
                self.assertEqual(self.rodar("init", "--juntar")[0], 1)
                self.assertEqual(list(foto(self.projeto)), ["AGENTS.md"])

    def test_arquivo_que_nao_e_utf8(self):
        (self.projeto / "AGENTS.md").write_bytes("ação".encode("latin-1"))
        self.assertEqual(self.rodar("init", "--juntar")[0], 1)
        self.assertEqual(foto(self.projeto), {"AGENTS.md": "ação".encode("latin-1")})

    def test_avisos(self):
        (self.kit / ".git").mkdir()
        (self.projeto / "AGENTS.override.md").write_text("x", encoding="utf-8")
        (self.projeto / "AGENTS.md").write_text("x" * prumo.LIMITE_CODEX, encoding="utf-8")
        tela = self.rodar("init", "--juntar", "--dry-run")[1]
        for trecho in ("Prumo/.git", "AGENTS.override.md existe", "32 KiB"):
            self.assertIn(trecho, tela)


class Abuso(Base):
    def atalho(self, de: Path, para: Path):
        de.parent.mkdir(parents=True, exist_ok=True)
        para.mkdir(parents=True, exist_ok=True)
        if sys.platform == "win32":  # junção não pede administrador
            subprocess.run(["cmd", "/c", "mklink", "/J", str(de), str(para)], check=True, capture_output=True)
            self.addCleanup(lambda: de.exists() and os.rmdir(de))
        else:
            de.symlink_to(para, target_is_directory=True)

    def test_nao_grava_por_atalho(self):
        fora = self.projeto.parent / "fora"
        for nome in (".claude", ".agents/skills", ".prumo"):
            with self.subTest(nome):
                self.atalho(self.projeto / nome, fora)
                self.assertIn(self.rodar("init")[0], (1, 3))
                self.assertEqual(list(fora.iterdir()), [])
                os.rmdir(self.projeto / nome) if sys.platform == "win32" else (self.projeto / nome).unlink()
        self.assertEqual(foto(self.projeto), {})

    def test_pastas_recusadas(self):
        outra = self.projeto.parent / "outra"
        outra.mkdir()
        arquivo = self.projeto / "a.txt"
        arquivo.write_text("x", encoding="utf-8")
        for ruim in (outra, arquivo, self.projeto / "nada", self.projeto.anchor, self.kit / "guides", "a\0b"):
            with self.subTest(ruim):
                self.assertEqual(self.rodar("init", projeto=ruim)[0], 3)
        with patch.object(Path, "home", return_value=self.projeto):
            self.assertEqual(self.rodar("init")[0], 3)
        self.assertEqual(list(foto(self.projeto)), ["a.txt"])

    def test_nome_do_kit_que_quebra_a_importacao(self):
        for nome in ("Meu Kit", "kit`x", "ação", "a@b"):
            novo = self.projeto / nome
            shutil.copytree(self.kit, novo)
            with self.subTest(nome), patch.object(prumo, "KIT", novo):
                self.assertEqual(self.rodar("init")[0], 3)
            shutil.rmtree(novo)

    def test_projeto_e_kit_com_o_mesmo_nome(self):
        igual = self.projeto.parent / "prumo"
        shutil.copytree(self.projeto, igual)
        with patch.object(prumo, "KIT", igual / "Prumo"):
            for comando in ("init", "check"):
                codigo, tela = self.rodar(comando, projeto=igual)
                self.assertEqual(codigo, 3)
                self.assertIn("mesmo nome", tela)
        self.assertEqual(foto(igual), {})

    def test_kit_na_raiz_nao_muda_nada(self):
        antes = foto(self.kit)
        self.assertEqual(self.rodar("init", projeto=self.kit)[0], 0)
        self.assertEqual(foto(self.kit), antes)

    def test_caixa_diferente_e_tipo_errado(self):
        (self.projeto / "agents.md").write_text("meu", encoding="utf-8")
        (self.projeto / ".codex").write_text("arquivo", encoding="utf-8")
        (self.projeto / "CLAUDE.md").mkdir()
        codigo, tela = self.rodar("init", "--juntar")
        self.assertEqual(codigo, 1)
        for trecho in ("outra caixa", "no lugar da pasta", "há uma pasta com esse nome"):
            self.assertIn(trecho, tela)
        self.assertEqual(sorted(foto(self.projeto)), [".codex", "agents.md"])

    def test_falha_no_meio_desfaz_tudo(self):
        (self.projeto / "AGENTS.md").write_bytes(b"meu\n")
        antes = foto(self.projeto)
        verdadeira = os.replace
        for falha_na in (1, 2, 9, 20):
            vezes = []

            def troca(de, para):
                vezes.append(para)
                if len(vezes) == falha_na:
                    raise PermissionError("negado")
                verdadeira(de, para)

            with self.subTest(falha_na), patch.object(prumo.os, "replace", troca):
                self.assertEqual(self.rodar("init", "--juntar")[0], 2)
                self.assertEqual(foto(self.projeto), antes)
                self.assertEqual(sorted(p.name for p in self.projeto.iterdir()), ["AGENTS.md", "Prumo"])

    def test_manifesto_adulterado(self):
        self.rodar("init")
        antes = foto(self.projeto)
        manifesto = self.projeto / prumo.MANIFESTO
        certo = json.loads(manifesto.read_text(encoding="utf-8"))
        for ruim in ("{", "[]", "null", '{"esquema": 2, "arquivos": {}}', '{"esquema": 1, "arquivos": {"a": 1}}', '{"esquema": 1, "arquivos": {"../fora.txt": "0"}}', "[" * 200_000):
            with self.subTest(ruim[:20]):
                manifesto.write_text(ruim, encoding="utf-8")
                self.assertEqual((self.rodar("init")[0], self.rodar("check")[0]), (3, 3))
        certo["arquivos"]["../../fora.txt\x1b[2J"] = "0" * 64
        manifesto.write_text(json.dumps(certo), encoding="utf-8")
        codigo, tela = self.rodar("init")
        self.assertEqual(codigo, 3)
        self.assertNotIn("\x1b", tela)
        manifesto.write_bytes(antes[prumo.MANIFESTO])
        self.assertEqual(foto(self.projeto), antes)

    def test_arquivo_protegido(self):
        agentes = self.projeto / "AGENTS.md"
        agentes.write_bytes(b"meu\n")
        agentes.chmod(0o444)
        self.addCleanup(agentes.chmod, 0o644)
        if os.access(agentes, os.W_OK):
            self.skipTest("administrador grava em tudo")
        self.assertEqual(self.rodar("init", "--juntar")[0], 1)
        with patch.object(prumo.os, "access", return_value=True):  # a proteção entrou depois do plano
            codigo, tela = self.rodar("init", "--juntar")
        if sys.platform == "win32":  # no Linux e no macOS, quem manda é a pasta
            self.assertEqual((codigo, foto(self.projeto)), (2, {"AGENTS.md": b"meu\n"}))
            self.assertIn("foi desfeito", tela)

    def test_avisa_o_que_nao_deu_para_desfazer(self):
        (self.projeto / "AGENTS.md").write_bytes(b"meu\n")
        verdadeira, vezes = os.replace, []

        def troca(de, para):
            vezes.append(para)
            if len(vezes) > 1:
                raise PermissionError("negado")
            verdadeira(de, para)

        with patch.object(prumo.os, "replace", troca):
            codigo, tela = self.rodar("init", "--juntar")
        self.assertEqual(codigo, 2)
        self.assertIn("Não deu para desfazer: AGENTS.md", tela)
        self.assertNotIn("foi desfeito", tela)

    def test_mudanca_entre_o_plano_e_a_gravacao(self):
        agentes = self.projeto / "AGENTS.md"
        agentes.write_bytes(b"meu\n")
        verdadeiro = prumo.avisos

        def salvar_no_meio(*argumentos):
            agentes.write_bytes(b"salvei agora\n")
            return verdadeiro(*argumentos)

        with patch.object(prumo, "avisos", salvar_no_meio):
            self.assertEqual(self.rodar("init", "--juntar")[0], 2)
        self.assertEqual(foto(self.projeto), {"AGENTS.md": b"salvei agora\n"})

    def test_kit_incompleto(self):
        for parte in (".claude/rules", ".claude/skills", ".claude/agents", ".claude/settings.json", "AGENTS.md", "guides/OPUS-CLAUDECODE.md"):
            with self.subTest(parte):
                (self.kit / parte).rename(self.kit / "fora")
                codigo, tela = self.rodar("init")
                self.assertEqual((codigo, foto(self.projeto)), (3, {}))
                self.assertIn("incompleta", tela)
                (self.kit / "fora").rename(self.kit / parte)

    def test_erro_de_uso(self):
        for argumentos in ([], ["apagar"], ["init", "--forcar"]):
            with self.subTest(argumentos), redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as saida:
                prumo.main(argumentos)
            self.assertEqual(saida.exception.code, 3)


class Adaptadores(unittest.TestCase):
    def test_codex_do_kit_igual_a_fonte(self):
        """Falhou? Rode python scripts/prumo.py adaptar."""
        esperado = prumo.codex("")
        for nome, conteudo in esperado.items():
            self.assertEqual(prumo.texto(ORIGINAL / nome), conteudo, nome)
        no_disco = {p.relative_to(ORIGINAL).as_posix() for pasta in (".agents", ".codex") for p in (ORIGINAL / pasta).rglob("*") if p.is_file()}
        self.assertEqual(no_disco, set(esperado))

    def test_formato_do_codex(self):
        try:
            import tomllib
        except ModuleNotFoundError:
            self.skipTest("tomllib chegou no Python 3.11")
        for kit in ("", "Prumo"):
            agente = tomllib.loads(prumo.codex(kit)[".codex/agents/revisor-seguranca.toml"])
            self.assertEqual(set(agente), {"name", "description", "developer_instructions"})
            self.assertIn("Não altera nada", agente["developer_instructions"])


if __name__ == "__main__":
    unittest.main()
