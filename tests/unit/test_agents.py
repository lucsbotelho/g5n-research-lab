"""Testes estáticos T0 dos agentes (AGENT_SPEC §10, §13). Stdlib; sem IA. Verificam arquivos, não comportamento."""
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
AGENTS = sorted((ROOT / ".claude" / "agents").glob("*.md"))
PROIBIDOS = {"skills", "memory", "mcpServers", "hooks", "background", "isolation", "color", "initialPrompt",
             "experimental", "autoCompactWindow", "omitClaudeMd", "permissionMode"}  # §4 + §9 (não validados)
ALLOWLIST = {"g5n-specialist", "g5n-research-specialist", "g5n-tone-engineer", "g5n-audio-engineer"}
ORQUESTRADOR = {"Read", "Grep", "Glob"}
PRODUTORAS_E_WEB = {"Write", "Edit", "Bash", "WebSearch", "WebFetch"}


def parse(path):
    txt = path.read_text(encoding="utf-8")
    m = re.match(r"---\n(.*?)\n---\n(.*)", txt, re.S)
    assert m, f"{path.name}: frontmatter ausente"
    fm = {}
    for linha in m.group(1).splitlines():
        k, _, v = linha.partition(":")
        fm[k.strip()] = v.strip()
    return fm, m.group(2), txt


def tools(valor):
    """'A, B, Agent(x, y)' → ({'A','B'}, {'x','y'})"""
    ag = re.search(r"Agent\(([^)]*)\)", valor)
    permitidos = {t.strip() for t in ag.group(1).split(",")} if ag else set()
    resto = re.sub(r"Agent\([^)]*\)", "", valor)
    return {t.strip() for t in resto.split(",") if t.strip()}, permitidos, bool(ag)


class Comuns(unittest.TestCase):
    def test_existe_ao_menos_um_agente(self):
        self.assertTrue(AGENTS)

    def test_criterios_comuns(self):
        for p in AGENTS:
            fm, corpo, txt = parse(p)
            with self.subTest(agente=p.name):
                self.assertLessEqual(len(txt.splitlines()), 80)
                self.assertEqual(fm.get("name"), p.stem)
                self.assertTrue(fm.get("description"))
                self.assertTrue(fm.get("tools"), "tools explícito: proibido omitir")
                self.assertIn(fm.get("model"), {"haiku", "sonnet"})
                self.assertFalse(PROIBIDOS & set(fm), PROIBIDOS & set(fm))
                self.assertNotIn("bypassPermissions", txt)
                for n in ("D-004", "D-003"):  # núcleo de segurança (§7)
                    self.assertIn(n, corpo)
                self.assertIn("Núcleo de segurança", corpo)

    def test_so_o_diretor_delega(self):
        for p in AGENTS:
            fm, _, _ = parse(p)
            _, _, tem_agent = tools(fm["tools"])
            self.assertEqual(tem_agent, p.stem == "g5n-director", p.name)
            if p.stem != "g5n-director":
                self.assertIn("Agent", fm.get("disallowedTools", ""), p.name)


@unittest.skipUnless((ROOT / ".claude" / "agents" / "g5n-director.md").exists(), "diretor ausente")
class Diretor(unittest.TestCase):
    def setUp(self):
        self.fm, self.corpo, self.txt = parse(ROOT / ".claude" / "agents" / "g5n-director.md")

    def test_ferramentas_e_allowlist_exatas(self):
        base, permitidos, tem = tools(self.fm["tools"])
        self.assertTrue(tem)
        self.assertEqual(base, ORQUESTRADOR)
        self.assertEqual(permitidos, ALLOWLIST)

    def test_sem_escrita_execucao_ou_web(self):
        base, _, _ = tools(self.fm["tools"])
        self.assertFalse(PRODUTORAS_E_WEB & base)
        reforco = {t.strip() for t in self.fm["disallowedTools"].split(",")}
        self.assertEqual(reforco, PRODUTORAS_E_WEB)

    def test_modelo_sem_maxturns_nao_validado(self):
        self.assertEqual(self.fm["model"], "sonnet")
        self.assertNotIn("maxTurns", self.fm)  # sob --agent não testado (AGENT_SPEC §9); limite via --max-turns/N

    def test_corpo_cita_schemas_e_campos_do_contrato_sem_drift(self):
        for nome in ("delegation", "result"):
            self.assertIn(f"schemas/{nome}.schema.json", self.corpo)
            self.assertTrue((ROOT / "schemas" / f"{nome}.schema.json").exists())
        props = json.loads((ROOT / "schemas" / "delegation.schema.json").read_text(encoding="utf-8"))["properties"]
        for campo in props:
            self.assertIn(campo, self.corpo, campo)
        self.assertIn("gap{reason, action, acceptance}", self.corpo)
        self.assertIn("Lacuna com consultor indicado", self.corpo)  # encadeia specialist → research-specialist
        self.assertIn("specialist haiku; demais sonnet", self.corpo)  # roteamento: não rebaixar consultores por padrão
        for lista in ("inputs[]", "refs[]", "acceptance[]", "limits{max_turns, model, effort}"):
            self.assertIn(lista, self.corpo, lista)  # formatos que o modelo errou no teste real (listas, limits)

    def test_tags_do_corpo_batem_com_o_renderizador(self):
        import sys
        sys.path.insert(0, str(ROOT / "scripts"))
        import render_tags
        linha = next(l for l in self.corpo.splitlines() if l.startswith("Ao humano"))
        self.assertEqual(re.findall(r"\[([A-Z]+)\]", linha), list(render_tags.VOCAB))

    def test_trata_incompletos_assincronia_e_ausencia_de_consultor(self):
        for trecho in ("assíncronos", "corte silencioso", "não é DONE", "não o simule", "um JSON"):
            self.assertIn(trecho, self.corpo, trecho)
        for estado in ("DONE", "PARTIAL", "BLOCKED", "FAILED", "CACHED"):
            self.assertIn(estado, self.corpo)

    def test_economia_nao_duplica_a_especificacao(self):
        self.assertLess(len(self.txt.splitlines()), 70)
        self.assertNotIn("Fronteiras anti-duplicação", self.corpo)
        for nome in ("D-043", "D-041", "D-045"):
            self.assertIn(nome, self.corpo)

    def test_nao_declara_consultores_como_existentes(self):
        self.assertNotRegex(self.corpo, r"existe[mn]? .*consultor|consultores (já )?implementados")


def _agente(nome):
    return parse(ROOT / ".claude" / "agents" / f"{nome}.md")


class Consultores(unittest.TestCase):
    """Perfis READER e RESEARCHER (AGENT_SPEC §3, §5): ferramentas, modelo, limites, sem escrita/execução/delegação."""

    def _comum(self, nome, base, modelo, turnos):
        fm, corpo, txt = _agente(nome)
        t, permitidos, tem_agent = tools(fm["tools"])
        self.assertEqual((t, tem_agent), (base, False))
        self.assertEqual((fm["model"], fm["maxTurns"]), (modelo, str(turnos)))
        reforco = {x.strip() for x in fm["disallowedTools"].split(",")}
        self.assertTrue({"Agent", "Write", "Edit", "Bash"} <= reforco)
        self.assertFalse({"Write", "Edit", "Bash", "Agent"} & t)
        self.assertIn("schemas/result.schema.json", corpo)
        self.assertIn("`blocked: null`", corpo)  # omissão de campo obrigatório visto no teste real (Sonnet)
        self.assertIn("(D-004)", corpo)
        self.assertIn("gap", corpo)
        return fm, corpo, txt

    def test_specialist_reader_haiku(self):
        fm, corpo, _ = self._comum("g5n-specialist", {"Read", "Grep", "Glob"}, "haiku", 5)
        self.assertNotRegex(fm["tools"], "Web")
        for x in ("WebSearch", "WebFetch"):
            self.assertIn(x, fm["disallowedTools"])
        for trecho in ("nunca vire zero", "de memória", "desconhecido"):
            self.assertIn(trecho, corpo, trecho)

    def test_research_specialist_researcher_sonnet_sem_write(self):
        fm, corpo, _ = self._comum("g5n-research-specialist", {"Read", "Grep", "Glob", "WebSearch", "WebFetch"}, "sonnet", 12)
        self.assertNotIn("Write", fm["tools"])
        for trecho in ("result.proposals[]", "knowledge-proposal.schema.json", "confirmado", "hipótese", "contradições",
                       "Local primeiro", "escrita", "`{ref, class, claim}`", "`{name, type, status}`",
                       "`gap` objeto `{reason, action, acceptance}`", "`contradictions` vazio"):
            self.assertIn(trecho, corpo, trecho)

    def test_tone_e_audio_producer_provisorio_sem_write_bash(self):
        for nome in ("g5n-tone-engineer", "g5n-audio-engineer"):
            fm, corpo, _ = self._comum(nome, {"Read", "Grep", "Glob"}, "sonnet", 12)
            self.assertNotIn("Write", fm["tools"])
            self.assertNotIn("Bash", fm["tools"])
            for x in ("WebSearch", "WebFetch"):
                self.assertIn(x, fm["disallowedTools"])
            self.assertIn("provisório", corpo)
            self.assertIn("**nunca** `status`/`summary`", corpo)  # envelope errado visto no teste real (Sonnet)
            self.assertIn('"blocked": null', corpo)
            self.assertIn("`technical`, `auditory` ou `physical`", corpo)
            self.assertIn("AGENT_SPEC.md` §18", corpo)  # ativação futura do perfil PRODUCER documentada

    def test_tone_regras_de_dominio(self):
        corpo = _agente("g5n-tone-engineer")[1]
        for trecho in ("Parametrização manual completa", "\"desconhecido\"", "nunca zero", "indeterminado", "Aproximação ≠ fidelidade",
                       "status: pending", "result.patch"):
            self.assertIn(trecho, corpo, trecho)

    def test_audio_regras_de_dominio(self):
        corpo = _agente("g5n-audio-engineer")[1]
        for trecho in ("dBFS e dBu", "comparable: false", "Reprodutibilidade", "Percepção ≠ evidência", "Medição única", "(D-009)"):
            self.assertIn(trecho, corpo, trecho)

    def test_diretor_nao_declara_validacao_deterministica_em_producao(self):
        corpo = _agente("g5n-director")[1]
        self.assertIn("ainda não está integrada ao fluxo (etapa 11)", corpo)

    def test_campos_da_proposta_no_corpo_sem_drift(self):
        props = json.loads((ROOT / "schemas" / "knowledge-proposal.schema.json").read_text(encoding="utf-8"))["properties"]
        corpo = _agente("g5n-research-specialist")[1]
        for campo in props:
            self.assertIn(campo, corpo, campo)

    def test_campos_obrigatorios_do_resultado_no_corpo(self):
        req = json.loads((ROOT / "schemas" / "result.schema.json").read_text(encoding="utf-8"))["required"]
        for nome in ("g5n-specialist", "g5n-research-specialist"):
            corpo = _agente(nome)[1]
            for campo in req:
                self.assertIn(campo, corpo, f"{nome}:{campo}")

    def test_diretor_so_delega_a_quem_existe_na_allowlist(self):
        _, permitidos, _ = tools(_agente("g5n-director")[0]["tools"])
        for p in AGENTS:
            if p.stem != "g5n-director":
                self.assertIn(p.stem, permitidos, p.stem)  # todo consultor implementado está na allowlist


if __name__ == "__main__":
    unittest.main()
