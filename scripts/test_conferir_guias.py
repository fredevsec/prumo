"""python -m unittest discover scripts"""
import io
import json
import re
import subprocess
import sys
import threading
import time
import unittest
from contextlib import redirect_stderr, redirect_stdout
from datetime import date
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import conferir_guias as c

HOJE = date(2027, 1, 2)


def item(tipo="npm", nome="react", coberta="19.3"):
    return {"tipo": tipo, "nome": nome, "guias": {"g.md": coberta}, "notas": "https://react.dev/versions", "seguranca": "https://react.dev/blog"}


class Versao(unittest.TestCase):
    def test_compara_ate_a_precisao_do_guia(self):
        for coberta, atual, nova in [("19.3", "19.3.9", False), ("19.3", "19.4.0", True), ("19", "19.9.9", False),
                                     ("19", "20.0.0", True), ("3.9", "3.10.0", True), ("25", "25", False)]:
            with self.subTest(coberta=coberta, atual=atual):
                self.assertIs(c.ha_linha_nova(coberta, atual), nova)

    def test_fonte_menor_que_o_guia_nao_e_linha_atual(self):
        for coberta, atual in [("3.10", "3.9.9"), ("91", "19.3.0")]:
            with self.subTest(coberta), self.assertRaises(c.Falha):
                c.ha_linha_nova(coberta, atual)

    def test_recusa_versao_hostil(self):
        for ruim in ["", "19.0.0-beta", "1\n", "\x1b[2J1.0", "9" * 50, "1; rm -rf", None, 19, "٣.1", "1.2.3.4.5"]:
            with self.subTest(ruim=ruim), self.assertRaises(c.Falha):
                c.numeros(ruim)

    def test_maior_ignora_previa_e_ordena_como_numero(self):
        self.assertEqual(c.maior(["27.0.0-alpha.1", "26.9.0", "26.15.1", "lixo"]), "26.15.1")


class Fonte(unittest.TestCase):
    def atual(self, tipo, nome, codigo=200, destino="", corpo=""):
        with patch.object(c, "buscar", return_value=(codigo, destino, corpo)) as busca:
            return c.versao_atual(tipo, nome), busca

    def test_nome_do_mapa_nao_monta_outro_endereco(self):
        for tipo, nome in [("npm", "../../evil"), ("npm", "a?b=c"), ("npm", "@evil.com/x"), ("github", "a/b/c"), ("github", "a/.."),
                           ("github", "a/b#"), ("pypi", "x/../y"), ("npm", None), ("url", "https://evil.test")]:
            with self.subTest(tipo=tipo, nome=nome), patch.object(c, "buscar") as busca:
                with self.assertRaises(c.Falha):
                    c.versao_atual(tipo, nome)
                busca.assert_not_called()

    def test_github_so_aceita_desvio_para_ele_mesmo(self):
        certo = "https://github.com/moby/moby/releases/tag/docker-v29.10.2"
        self.assertEqual(self.atual("github", "moby/moby", 302, certo)[0], "29.10.2")
        for ruim in ["", "http://github.com/a/b/releases/tag/v1", "https://github.com.evil.test/a/b/releases/tag/v1",
                     "https://github.com@evil.test/a/b/releases/tag/v1", "https://github.com/login", "https://[x", "https://github.com/a/b/releases/tag/v2-rc.1",
                     "https://github.com/outro/b/releases/tag/v1", "https://github.com/a/outro/releases/tag/v1", "https://github.com/a/bb/releases/tag/v1",
                     "https://github.com/a/b/releases/tag/v1?x=1", "https://github.com/a/b/releases/tag/v1#x", "https://github.com:8443/a/b/releases/tag/v1"]:
            with self.subTest(ruim), self.assertRaises(c.Falha):
                self.atual("github", "a/b", 302, ruim)

    def test_github_exige_desvio_e_trata_o_nome_como_texto(self):
        certo = "https://github.com/A/B.c/releases/tag/v1.2"
        self.assertEqual(self.atual("github", "a/b.c", 302, certo)[0], "1.2")
        for codigo, destino in [(200, certo), (301, certo), (302, certo.replace("B.c", "Bxc"))]:
            with self.subTest(codigo=codigo, destino=destino), self.assertRaises(c.Falha):
                self.atual("github", "a/b.c", codigo, destino)

    def test_resposta_estragada_ou_desviada_vira_falha(self):
        for codigo, corpo in [(200, "<html>"), (200, "[]"), (200, "{}"), (200, "null"), (200, '{"version": 19}'),
                              (200, '{"version": "20.0.0-rc.1"}'), (302, '{"version": "19.3.0"}'), (200, "[" * 200_000)]:
            with self.subTest(codigo=codigo, corpo=corpo), self.assertRaises(c.Falha):
                self.atual("npm", "react", codigo, "https://evil.test", corpo)

    def test_cada_fonte_pega_a_estavel_mais_nova(self):
        casos = {
            "node": ('[{"version":"v27.0.0-alpha.1"},{"version":"v26.9.0"},{"version":"v26.15.1"}]', "26.15.1"),
            "python": ('[{"name":"Python 3.9.1"},{"name":"Python 3.15.3"},{"name":"Python 3.16.0a1"}]', "3.15.3"),
            "go": ('[{"version":"go1.28","stable":false},{"version":"go1.27.5","stable":true}]', "1.27.5"),
            "php": ('{"9":{"version":"9.0.1"},"8":{"version":"8.6.1"},"3":{"version":"3.0.x (latest)"}}', "9.0.1"),
            "dotnet": ('{"releases-index":[{"latest-release":"12.0.0-preview.1"},{"latest-release":"11.0.1"},{"latest-release":"9.0.9"}]}', "11.0.1"),
            "java": ('{"most_recent_lts":25,"most_recent_feature_release":27}', "25"),
            "swift": ('[{"name":"6.4.4"},{"name":"5.10.1"}]', "6.4.4"),
            "dart": ('{"version":"3.14.5"}', "3.14.5"),
            "ruby": ("name\turl\nruby-4.0.10\tx\nruby-4.1.0\tx\nruby-4.2.0-preview1\tx\n", "4.1.0"),
            "solidity": ('{"builds":[{"version":"0.9.1"}],"latestRelease":"0.9.0"}', "0.9.0"),
            "postgresql": ('[{"major":"20","latestMinor":"0","current":false},{"major":"19","latestMinor":"0","current":true}]', "19.0"),
            "kubernetes": ("v1.38.0\n", "1.38.0"),
            "lua": ("<a>Lua 5.4.8</a> <a>Lua 5.5.1</a> Lua 5.6.0-rc1", "5.5.1"),
            "gcc": ("<a>GCC 15.3</a><a>GCC 16.2</a>", "16.2"),
        }
        self.assertEqual(casos.keys(), c.FIXOS.keys())
        for tipo, (corpo, certa) in casos.items():
            with self.subTest(tipo):
                self.assertEqual(self.atual(tipo, None, corpo=corpo)[0], certa)
        for tipo, corpo in {"npm": '{"version":"19.3.1"}', "pypi": '{"info":{"version":"19.3.1"}}',
                            "crates": '{"crate":{"max_stable_version":"19.3.1","newest_version":"20.0.0"}}'}.items():
            with self.subTest(tipo):
                self.assertEqual(self.atual(tipo, "x", corpo=corpo)[0], "19.3.1")

    def test_endereco_de_leitura_so_de_site_oficial(self):
        for bom in ("https://react.dev/blog", "https://github.com/redis/redis/releases"):
            self.assertTrue(c.endereco_oficial(bom), bom)
        for ruim in ("https://evil.test", "http://react.dev", "https://react.dev.evil.test", "https://react.dev@evil.test", "https://[x",
                     "https://github.com/estranho/redis", "https://github.com", "https://github.com/redis/../estranho/x", None, 1):
            self.assertFalse(c.endereco_oficial(ruim), ruim)

    def test_todos_os_enderecos_sao_https(self):
        for url in [*c.FIXOS.values(), *(m for m, _ in c.COM_NOME.values())]:
            self.assertTrue(url.startswith("https://"), url)


class Rede(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pedidos = []

        class Servidor(BaseHTTPRequestHandler):
            def do_GET(self):
                cls.pedidos.append(self.path)
                if self.path == "/desvio":
                    self.send_response(302)
                    self.send_header("Location", "/segredo")
                    self.end_headers()
                    return
                if self.path == "/estranho":
                    self.wfile.write(b"isto nao e http\r\n\r\n")
                    return
                if self.path == "/gotejado":
                    try:
                        self.wfile.write(b"HTTP/1.0 200 OK\r\n")
                        for _ in range(30):
                            self.wfile.write(b"X-A: b\r\n")
                            time.sleep(0.1)
                    except OSError:
                        pass
                    return
                self.send_response(500 if self.path == "/quebrado" else 200)
                if self.path == "/cortado":
                    self.send_header("Content-Length", "99")
                self.end_headers()
                try:
                    self.wfile.write(b"x" * (c.LIMITE_BYTES + 1 if self.path == "/grande" else 3))
                except OSError:
                    pass

            def log_message(self, *_):
                pass

        cls.servidor = HTTPServer(("127.0.0.1", 0), Servidor)
        threading.Thread(target=cls.servidor.serve_forever, daemon=True).start()
        cls.base = f"http://127.0.0.1:{cls.servidor.server_port}"

    @classmethod
    def tearDownClass(cls):
        cls.servidor.shutdown()
        cls.servidor.server_close()

    def test_nao_segue_desvio(self):
        self.assertEqual(c.buscar(self.base + "/desvio"), (302, "/segredo", ""))
        self.assertNotIn("/segredo", self.pedidos)

    def test_corta_resposta_grande_erro_e_fora_do_ar(self):
        for caminho in ("/grande", "/quebrado", "/estranho", "/cortado"):
            with self.subTest(caminho), self.assertRaises(c.Falha):
                c.buscar(self.base + caminho)
        with self.assertRaises(c.Falha):
            c.buscar("http://127.0.0.1:1/")
        self.assertEqual(c.buscar(self.base + "/ok"), (200, "", "xxx"))


    def test_prazo_vale_para_servidor_que_goteja(self):
        inicio = time.monotonic()
        with patch.object(c, "PRAZO_S", 0.5), self.assertRaisesRegex(c.Falha, "demorou"):
            c.buscar(self.base + "/gotejado")
        self.assertLess(time.monotonic() - inicio, 2)


class Situacao(unittest.TestCase):
    def situacao(self, atual, texto="Conferido em 01/01/2027, para React 19.3.", extra=None, **troca):
        with TemporaryDirectory() as pasta:
            (Path(pasta) / "guides").mkdir()
            (Path(pasta) / "guides" / "g.md").write_bytes(texto if isinstance(texto, bytes) else texto.encode())
            efeito = {"side_effect": atual} if isinstance(atual, Exception) else {"return_value": atual}
            with patch.object(c, "RAIZ", Path(pasta)), patch.object(c, "versao_atual", **efeito):
                return c.conferir("react", item(**troca) | (extra or {}), 90, HOJE)[0]["situacao"]

    def test_situacoes(self):
        self.assertEqual(self.situacao("19.3.1"), "linha_atual")
        self.assertEqual(self.situacao("19.4.0"), "revisar")
        self.assertEqual(self.situacao("19.3.1", "Conferido em 01/09/2026, para React 19.3."), "revisar")

    def test_correcao_nova_na_mesma_linha_nao_e_chamada_de_segura(self):
        with redirect_stdout(io.StringIO()) as tela, patch.object(c, "versao_atual", return_value="2.5.99"):
            c.main(["--so", "kotlin"])
        self.assertIn("não prova correção segura", tela.getvalue())
        self.assertNotIn("em dia", tela.getvalue())

    def test_atalho_para_fora_da_pasta_nao_e_lido(self):
        with TemporaryDirectory() as pasta:
            guias = Path(pasta) / "guides"
            guias.mkdir()
            (Path(pasta) / "fora").mkdir()
            (Path(pasta) / "fora" / "g.md").write_text("Conferido em 01/01/2027, para React 19.3.", encoding="utf-8")
            if sys.platform == "win32":  # junção não pede administrador, link simbólico pede
                subprocess.run(["cmd", "/c", "mklink", "/J", str(guias / "x"), str(Path(pasta) / "fora")], check=True, capture_output=True)
            else:
                (guias / "x").symlink_to(Path(pasta) / "fora", target_is_directory=True)
            self.assertTrue((guias / "x" / "g.md").exists())
            with patch.object(c, "RAIZ", Path(pasta)):
                for guia in ("x/g.md", "../fora/g.md", str(Path(pasta) / "fora" / "g.md")):
                    with self.subTest(guia), self.assertRaisesRegex(c.Falha, "fora da pasta"):
                        c.cabecalho(guia)
            (guias / "x").rmdir() if sys.platform == "win32" else (guias / "x").unlink()

    def test_falha_nunca_vira_linha_atual(self):
        self.assertEqual(self.situacao(c.Falha("sem resposta")), "nao_conferido")
        for texto in ["sem data", b"\xff\xfe", "Conferido em 99/99/2027, para React 19.3.", "Conferido em 01/01/2028, para React 19.3."]:
            with self.subTest(texto):
                self.assertEqual(self.situacao("19.3.1", texto), "nao_conferido")

    def test_mapa_adiantado_sem_guia_revisto_e_acusado(self):
        for coberta in ("19.4", "9.3", "19.30"):
            self.assertEqual(self.situacao("19.3.1", coberta=coberta), "nao_conferido", coberta)
        # O dia e o padrão da linguagem não contam como versão
        self.assertEqual(self.situacao("26.1.0", "Conferido em 26/12/2026, para Node 24.", coberta="26"), "nao_conferido")
        texto = "Conferido em 01/01/2027, para GCC 16, com C23."
        self.assertEqual(self.situacao("23.1.0", texto, {"rotulo": "Clang"}, coberta="23"), "nao_conferido")
        self.assertEqual(self.situacao("16.2", texto, {"rotulo": "GCC"}, coberta="16"), "linha_atual")

    def test_guia_ausente_e_site_falso(self):
        self.assertEqual(self.situacao("19.3.1", extra={"guias": {"outro.md": "19.3"}}), "nao_conferido")
        self.assertEqual(self.situacao("19.3.1", extra={"notas": "https://evil.test"}), "nao_conferido")


class Mapa(unittest.TestCase):
    mapa = json.loads(c.MAPA.read_text(encoding="utf-8"))["tecnologias"]

    def test_todo_guia_de_linguagem_esta_no_mapa(self):
        no_mapa = {g for i in self.mapa.values() for g in i["guias"]}
        fora_de_proposito = {"codigo/README.md", "securecode/README.md", "securecode/modelo-de-ameacas.md"}
        pasta = c.RAIZ / "guides"
        no_disco = {p.relative_to(pasta).as_posix() for sub in ("codigo", "securecode") for p in (pasta / sub).glob("*.md")}
        self.assertEqual(no_disco - fora_de_proposito, no_mapa - {"UX-UI.md"})

    def test_fontes_sao_https_e_tipo_conhecido(self):
        for nome, i in self.mapa.items():
            self.assertIn(i["tipo"], {"manual", *c.FIXOS, *c.COM_NOME}, nome)
            self.assertTrue(c.endereco_oficial(i["notas"]) and c.endereco_oficial(i["seguranca"]), nome)

    def rodar(self, *argumentos, **efeito):
        with redirect_stderr(io.StringIO()), redirect_stdout(io.StringIO()) as tela, patch.object(c, "versao_atual", **efeito) as busca:
            try:
                codigo = c.main(list(argumentos))
            except SystemExit as saida:
                codigo = saida.code
        return codigo, tela.getvalue(), busca

    def test_erro_de_uso_sai_com_3_e_nao_consulta(self):
        for argumentos in (["--so", "react,cobol"], ["--so", ","], ["--so", ""], ["--so", " "], ["--inventada"]):
            with self.subTest(argumentos):
                codigo, _, busca = self.rodar(*argumentos)
                self.assertEqual(codigo, 3)
                busca.assert_not_called()

    def test_codigos_de_saida(self):
        self.assertEqual(self.rodar("--so", "kotlin", return_value="2.5.0")[0], 0)
        self.assertEqual(self.rodar("--so", "kotlin", return_value="9999.0")[0], 1)
        self.assertEqual(self.rodar("--so", "kotlin", side_effect=c.Falha("x"))[0], 2)
        codigo, tela, _ = self.rodar("--so", "docker", "--json", return_value="9999.0")
        self.assertEqual(codigo, 1)
        self.assertIn("securecode/docker.md", [linha["guia"] for linha in json.loads(tela)])

    def test_uma_fonte_ruim_nao_apaga_as_outras(self):
        def atual(tipo, nome):
            if nome == "redis/redis":
                raise c.Falha("desvio inesperado")
            return "9999.0"

        codigo, tela, _ = self.rodar("--so", "react,redis", "--json", side_effect=atual)
        self.assertEqual((codigo, len(json.loads(tela))), (2, 3))

    def test_mapa_ruim_sai_com_3(self):
        base = {"validade_dias": 90, "tecnologias": {"react": item()}}
        for nome, texto in {
            "quebrado": "{", "lista": "[]", "sem itens": '{"validade_dias":90,"tecnologias":{}}', "fundo": "[" * 200_000,
            "terminal": json.dumps(base).replace("19.3", "\\u001b[2J"), "caminho": json.dumps(base).replace("g.md", "../../segredo"),
            "prazo": json.dumps(base | {"validade_dias": "90"}),
        }.items():
            with self.subTest(nome), TemporaryDirectory() as pasta:
                arquivo = Path(pasta) / "fontes.json"
                arquivo.write_text(texto, encoding="utf-8")
                with patch.object(c, "MAPA", arquivo):
                    self.assertEqual(self.rodar()[0], 3)

    def test_caminho_do_mapa_so_dentro_de_guides(self):
        for guia in ("codigo/react.md", "UX-UI.md", "securecode/c-cpp.md"):
            self.assertTrue(c.CAMINHO.fullmatch(guia), guia)
        for guia in ("../x.md", "a/../x.md", "/etc/x.md", "C:x.md", "C:/x.md", r"C:\x.md", r"\\srv\p\x.md", "//srv/p/x.md", r"\x.md", r"a\x.md",
                     "./x.md", "a//x.md", "x.md:oculto", "x.md\n", "x.txt", ".env", ""):
            with self.subTest(guia), TemporaryDirectory() as pasta:
                arquivo = Path(pasta) / "fontes.json"
                arquivo.write_text(json.dumps({"validade_dias": 90, "tecnologias": {"react": item() | {"guias": {guia: "19.3"}}}}), encoding="utf-8")
                with patch.object(c, "MAPA", arquivo):
                    self.assertEqual(self.rodar()[0], 3)


class Kit(unittest.TestCase):
    def test_mesma_versao_em_todo_o_kit(self):
        def achar(arquivo, padrao):
            return re.search(padrao, (c.RAIZ / arquivo).read_text(encoding="utf-8"), re.M)[1]

        versao = achar("CHANGELOG.md", r"^## v([0-9.]+) ")
        self.assertEqual(achar("README.md", r"^# .* · v([0-9.]+)$"), versao)
        self.assertEqual(achar("AGENTS.md", r"^# .* · v([0-9.]+)$"), versao)
        self.assertEqual(achar("REVIEW.md", r"^## Edição v([0-9.]+) "), versao)
        self.assertEqual(achar("AGENTS.md", r"IUP-([0-9]+)-FIM"), versao.replace(".", ""))
        self.assertFalse("@@" in (c.RAIZ / "REVIEW.md").read_text(encoding="utf-8"), "registro por preencher")

    def test_links_entre_arquivos_existem(self):
        for arquivo in c.RAIZ.rglob("*.md"):
            if {"node_modules", ".git"} & set(arquivo.parts):
                continue
            texto = re.sub(r"```.*?```", "", arquivo.read_text(encoding="utf-8"), flags=re.S)
            for alvo in re.findall(r"\]\(([^)\s#]+)", texto):
                if not re.match(r"[a-z]+:", alvo):
                    self.assertTrue((arquivo.parent / alvo).exists(), f"{arquivo.name} aponta para {alvo}")

    def test_acao_de_terceiro_fixada_pelo_sha(self):
        fluxo = (c.RAIZ / ".github/workflows/kit.yml").read_text(encoding="utf-8")
        usos = re.findall(r"uses: (.+)", fluxo)
        self.assertTrue(usos)
        for uso in usos:
            self.assertRegex(uso, r"^[\w-]+/[\w-]+@[0-9a-f]{40} # v[0-9.]+$")


if __name__ == "__main__":
    unittest.main()
