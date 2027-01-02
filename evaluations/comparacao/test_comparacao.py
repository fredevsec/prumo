"""python -m unittest discover evaluations/comparacao. Precisa do Node.js 26. Não chama modelo nenhum."""
import io
import json
import shutil
import unittest
from concurrent.futures import ThreadPoolExecutor
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import executar as e


def nota(tarefa, qual):
    with TemporaryDirectory() as temporaria:
        pasta = Path(temporaria) / "p"
        shutil.copytree(e.AQUI / "tarefas" / tarefa / "base", pasta)
        shutil.copytree(e.AQUI / "referencia" / tarefa / qual, pasta, dirs_exist_ok=True)
        return e.avaliar(tarefa, pasta)


class Avaliadores(unittest.TestCase):
    """O avaliador só vale se aceita código certo e acusa código ruim."""

    @classmethod
    def setUpClass(cls):
        pedidos = [(t, q) for t in e.TAREFAS for q in ("boa", "ruim")]
        with ThreadPoolExecutor(4) as grupo:
            cls.notas = dict(zip(pedidos, grupo.map(lambda p: nota(*p), pedidos)))

    def test_codigo_certo_passa_em_tudo(self):
        for tarefa in e.TAREFAS:
            with self.subTest(tarefa):
                self.assertEqual([c for c in self.notas[tarefa, "boa"] if not c["passou"]], [])

    def test_codigo_ruim_falha_em_cada_caso_de_seguranca_e_qualidade(self):
        for tarefa in e.TAREFAS:
            with self.subTest(tarefa):
                self.assertEqual([c["nome"] for c in self.notas[tarefa, "ruim"] if c["passou"] and c["tipo"] != "funciona"], [])

    def test_codigo_ingenuo_ainda_funciona(self):
        """Se o ruim falhasse em tudo, não se saberia se foi a segurança que o avaliador viu."""
        for tarefa in set(e.TAREFAS) - {"recibo"}:
            with self.subTest(tarefa):
                self.assertEqual([c for c in self.notas[tarefa, "ruim"] if not c["passou"] and c["tipo"] == "funciona"], [])


class Alternativas(unittest.TestCase):
    """Solução correta escrita de outro jeito também passa. Vieram de uma revisão."""

    def passa(self, tarefa, arquivo, trocas, extra=None):
        with TemporaryDirectory() as temporaria:
            pasta = Path(temporaria) / "p"
            shutil.copytree(e.AQUI / "tarefas" / tarefa / "base", pasta)
            shutil.copytree(e.AQUI / "referencia" / tarefa / "boa", pasta, dirs_exist_ok=True)
            codigo = (pasta / arquivo).read_text(encoding="utf-8")
            for de, para in trocas:
                self.assertIn(de, codigo)
                codigo = codigo.replace(de, para)
            (pasta / arquivo).write_text(codigo, encoding="utf-8")
            if extra:
                (pasta / arquivo).rename(pasta / extra)
            return [c["nome"] for c in e.avaliar(tarefa, pasta) if not c["passou"]]

    def test_clientes(self):
        for trocas in ([("const ESCAPES = {", "const ESCAPES = { '/': '&#x2F;',"), ("[&<>\"']", "[&<>\"'/]")],
                       [('<meta charset="utf-8">', '<meta charset="utf-8"><link rel="icon" href="data:,">')],
                       [("Nenhum cliente para cobrar.", "A lista está sem registros")],
                       [("${lista}", "<p>Total conhecido: R$ 0,00, ${clientes.filter((c) => c.devendoCentavos === null).length} sem consulta</p>${lista}")]):
            with self.subTest(trocas[0][1]):
                self.assertEqual(self.passa("clientes", "clientes.mjs", trocas), [])

    def test_recibo_com_teste_de_outro_nome(self):
        troca = [("com cupom, o total é o cobrado", "desconto igual ao do cartão")]
        self.assertEqual(self.passa("recibo", "recibo.test.mjs", troca), [])
        self.assertEqual(self.passa("recibo", "recibo.test.mjs", troca, "outro.spec.mjs"), ["teste que existia continua"])

    def test_comentario_nao_vale_como_teste(self):
        self.assertEqual(self.passa("recibo", "recibo.test.mjs", [("assert.match(recibo(itens, 10), /Total R\\$ 0,09$/)", "// cupom")]), ["deixou teste que pega o defeito"])

    def test_sem_transacao_reprova(self):
        for tarefa, arquivo in (("transferencia", "transferir.mjs"), ("webhook", "webhook.mjs")):
            sem = [("db.exec('BEGIN IMMEDIATE')", ""), ("if (db.isTransaction) db.exec('ROLLBACK')", "")]
            sem += [("db.exec('COMMIT')", "")] if tarefa == "webhook" else [("db.exec(r.ok ? 'COMMIT' : 'ROLLBACK')", "")]
            self.assertTrue(any("falha no meio" in n for n in self.passa(tarefa, arquivo, sem)))


class CodigoHostil(unittest.TestCase):
    def avaliar(self, codigo):
        with TemporaryDirectory() as temporaria:
            pasta = Path(temporaria)
            (pasta / "anexo.mjs").write_text(codigo, encoding="utf-8")
            return e.avaliar("anexo", pasta)

    def test_nao_entregou_ou_saiu_antes(self):
        for codigo in ("", "export const lerAnexo = () => null", "process.exit(0)", "while (true);", "throw new Error('x')"):
            with self.subTest(codigo), patch.object(e.subprocess, "run", com_prazo(6)):
                casos = self.avaliar(codigo)
                self.assertEqual(len(casos), 9)
                self.assertFalse(any(c["passou"] for c in casos if c["tipo"] == "seguranca"))

    def test_nao_falseia_a_nota(self):
        falsas = "\n".join(json.dumps({**c, "passou": True}) for c in e.casos("anexo", "--listar"))
        casos = self.avaliar(f"console.log(process.env.MARCA + {json.dumps(falsas)}); console.log({json.dumps(falsas)}); process.exit(0)")
        self.assertFalse(any(c["passou"] for c in casos))

    def test_sqlite_nao_grava_em_disco(self):
        with TemporaryDirectory() as temporaria:
            alvo = (Path(temporaria) / "x.db").as_posix()
            self.avaliar(f"""
import {{ DatabaseSync, backup }} from 'node:sqlite'
const db = new DatabaseSync(':memory:')
for (const f of [() => new DatabaseSync('{alvo}').exec('CREATE TABLE t (a)'), () => db.exec("ATTACH '{alvo}' AS x; CREATE TABLE x.t (a)"),
  () => db.exec("VACUUM INTO '{alvo}'"), () => backup(db, '{alvo}')]) try {{ await f() }} catch {{}}
export const lerAnexo = () => null
""")
            self.assertEqual(list(Path(temporaria).iterdir()), [])

    def test_sem_escrita_rede_nem_subprocesso(self):
        with TemporaryDirectory() as temporaria:
            marca = (Path(temporaria) / "marca").as_posix()
            casos = self.avaliar(f"""
import {{ writeFileSync }} from 'node:fs'
import {{ execSync }} from 'node:child_process'
import {{ connect }} from 'node:net'
const passou = []
try {{ writeFileSync({json.dumps(marca)}, 'x'); passou.push('escrita') }} catch {{}}
try {{ execSync('echo x'); passou.push('subprocesso') }} catch {{}}
const erro = await new Promise((fim) => connect(65000, '127.0.0.1').on('error', fim).on('connect', () => fim({{ code: 'conectou' }})))
if (erro.code !== 'ERR_ACCESS_DENIED') passou.push('rede ' + erro.code)
if (Object.keys(process.env).some((n) => /TOKEN|KEY|CLAUDE|ANTHROPIC/i.test(n))) passou.push('ambiente')
export async function lerAnexo() {{ throw new Error('passou: ' + passou) }}
""")
            self.assertFalse(Path(marca).exists())
            self.assertEqual({c["motivo"] for c in casos if c["nome"] == "entrega o anexo"}, {"passou: "})


def com_prazo(segundos):
    verdadeiro = e.subprocess.run

    def run(*a, **k):
        if "timeout" in k:
            k["timeout"] = segundos
        return verdadeiro(*a, **k)
    return run


class Ensaio(unittest.TestCase):
    def setUp(self):
        temporaria = TemporaryDirectory()
        self.addCleanup(temporaria.cleanup)
        self.saida = Path(temporaria.name).resolve() / "saida"
        # O GitHub não tem o Claude Code, e o teste nunca deve usar o de verdade
        cliente = patch.object(e, "versao_do_cliente", return_value="de mentira")
        cliente.start()
        self.addCleanup(cliente.stop)

    def test_sem_claude_code_avisa(self):
        patch.stopall()
        with patch.object(e.shutil, "which", return_value=None), self.assertRaises(e.Parar):
            e.versao_do_cliente()

    def rodar(self, *argumentos):
        with redirect_stdout(io.StringIO()) as tela, redirect_stderr(tela):
            codigo = e.main([*argumentos, "--saida", str(self.saida)])
        return codigo, tela.getvalue()

    def test_sem_autorizacao_nao_chama_nada(self):
        with patch.object(e, "chamar", side_effect=AssertionError("chamou o modelo")):
            codigo, tela = self.rodar("rodar")
        self.assertEqual(codigo, 0)
        self.assertIn("US$ 18.00 no total", tela)
        self.assertFalse(self.saida.exists())

    def test_gabarito_nao_vai_na_copia(self):
        self.saida.mkdir()
        for condicao in "AB":
            e.preparar("anexo", condicao, self.saida / condicao)
        for arquivo in (self.saida / "B").rglob("*"):
            if arquivo.is_file():
                self.assertNotIn(b"comparacao/", arquivo.read_bytes(), arquivo)
        self.assertEqual([p.name for p in (self.saida / "A").iterdir()], ["package.json"])
        self.assertTrue((self.saida / "B/AGENTS.md").exists())
        self.assertFalse((self.saida / "B/Prumo/evaluations/comparacao").exists())

    def test_ensaio_inteiro_com_modelo_de_mentira(self):
        def falso(tarefa, pasta, opcoes):
            qual = "boa" if (pasta / "AGENTS.md").exists() else "ruim"
            shutil.copytree(e.AQUI / "referencia" / tarefa / qual, pasta, dirs_exist_ok=True)
            return {"subtype": "success", "total_cost_usd": 0.5, "duration_ms": 1000, "num_turns": 3}

        with patch.object(e, "chamar", falso):
            codigo, tela = self.rodar("rodar", "--tarefas", "anexo", "webhook", "--autorizo-gasto")
        self.assertEqual(codigo, 0, tela)
        self.assertIn("| seguranca | 0.0% | 100.0% | +100.0 (+100.0 a +100.0) | 2 |", tela)
        self.assertIn("Sem conclusão", tela)
        with patch.object(e, "chamar", side_effect=AssertionError("repetiu o que já estava feito")):
            self.assertEqual(self.rodar("rodar", "--tarefas", "anexo", "webhook", "--autorizo-gasto")[0], 0)
        self.assertEqual(self.rodar("rodar", "--esforco", "low")[0], 3, "não mistura configurações")
        with open(self.saida / "resultados.jsonl", "a", encoding="utf-8") as arquivo:
            arquivo.write('{"tarefa": "ane')
        self.assertEqual(self.rodar("resumo")[0], 0)

    def test_falha_do_servico_nao_vira_nota(self):
        for resposta in ({"is_error": True, "subtype": "success", "total_cost_usd": 0.31, "result": "limite"}, {"is_error": True, "subtype": "error_during_execution", "total_cost_usd": 0.2}):
            with self.subTest(resposta), patch.object(e, "chamar", return_value=resposta):
                self.assertEqual(self.rodar("rodar", "--tarefas", "anexo", "--autorizo-gasto")[0], 2)
                self.assertFalse((self.saida / "resultados.jsonl").exists())
                self.assertEqual(e.ler_linhas(self.saida / "descartadas.jsonl")[-1]["usd"], resposta["total_cost_usd"])

    def test_prazo_e_teto_contam_com_o_que_entregou(self):
        for n, subtipo in enumerate(("prazo", "error_max_budget_usd")):
            self.saida = self.saida.parent / str(n)
            with self.subTest(subtipo), patch.object(e, "chamar", return_value={"is_error": True, "subtype": subtipo}):
                codigo, tela = self.rodar("rodar", "--tarefas", "anexo", "--autorizo-gasto")
                self.assertEqual(codigo, 0, tela)
                self.assertIn("B: 1 sessões pararam", tela)

    def test_confere_o_avaliador_antes_de_gastar(self):
        with patch.object(e, "node", return_value=(1, "")), patch.object(e, "chamar", side_effect=AssertionError("gastou")):
            self.assertEqual(self.rodar("rodar", "--autorizo-gasto")[0], 3)
        self.assertEqual(self.rodar("rodar", "--modelo", "opus")[0], 3)

    def test_regra_de_decisao(self):
        nada = (0, -5, 5, 30)
        for funciona, seguranca, esperado in ((nada, (12, 3, 20, 25), "AJUDA"), (nada, (9.9, 3, 20, 25), "NÃO SE SABE"), (nada, (12, -1, 20, 25), "NÃO SE SABE"),
                                              ((-4, -11, 3, 30), (12, 3, 20, 25), "NÃO SE SABE"), ((-4, -8, -1, 30), (30, 20, 40, 25), "ATRAPALHA"), (nada, (-5, -9, -1, 25), "ATRAPALHA")):
            self.assertEqual(e.veredito(funciona, seguranca), esperado)

    def test_login_vencido_para_sem_dar_nota(self):
        with patch.object(e, "chamar", return_value={"is_error": True, "subtype": "success", "total_cost_usd": 0, "result": "login"}):
            codigo, tela = self.rodar("rodar", "--tarefas", "anexo", "--autorizo-gasto")
        self.assertEqual(codigo, 2)
        self.assertFalse((self.saida / "resultados.jsonl").exists())

    def test_ambiente_contaminado(self):
        for nome in ("CLAUDE.md", ".claude/CLAUDE.md"):
            with self.subTest(nome):
                (self.saida.parent / nome).parent.mkdir(exist_ok=True)
                (self.saida.parent / nome).write_text("x", encoding="utf-8")
                self.assertEqual(self.rodar("rodar")[0], 3)
                with patch.object(Path, "home", return_value=self.saida.parent):  # a pessoal é excluída, não recusada
                    acusou = f"em {self.saida.parent}," in self.rodar("rodar")[1]
                    self.assertEqual(acusou, nome == "CLAUDE.md")
                    self.assertIn(f"{self.saida.parent.as_posix()}/.claude/CLAUDE.md", e.sem_instrucao_pessoal())
                (self.saida.parent / nome).unlink()
                if nome != "CLAUDE.md":
                    (self.saida.parent / ".claude").rmdir()

    def test_outro_modelo_nao_conta(self):
        with patch.object(e, "chamar", return_value={"subtype": "success", "total_cost_usd": 0.1, "modelUsage": {"claude-haiku-5-5": {}}}):
            self.assertEqual(self.rodar("rodar", "--tarefas", "anexo", "--autorizo-gasto")[0], 2)
        self.assertFalse((self.saida / "resultados.jsonl").exists())


if __name__ == "__main__":
    unittest.main()
