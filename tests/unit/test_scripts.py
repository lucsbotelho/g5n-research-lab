"""Testes determinísticos (stdlib). Só usam repositórios temporários e dados fictícios.
Executar: python -m unittest discover -s tests/unit -v
"""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
import git_gate  # noqa: E402
import session_init  # noqa: E402

ENV = {**os.environ, "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1"}
for k in ("GIT_AUTHOR_NAME", "GIT_AUTHOR_EMAIL", "GIT_COMMITTER_NAME", "GIT_COMMITTER_EMAIL"):
    ENV.pop(k, None)
os.environ.update(ENV)  # o código sob teste herda o ambiente isolado

OK_EMAIL = "pessoa@example.invalid"


def sh(cwd, *args):
    subprocess.run(["git", "-C", str(cwd), *args], check=True, capture_output=True, env=ENV)


def novo_repo(tmp, email=OK_EMAIL, esperado=OK_EMAIL):
    sh(tmp, "init", "-q")
    sh(tmp, "config", "user.name", "Pessoa Ficticia")
    sh(tmp, "config", "user.email", email)
    if esperado:
        sh(tmp, "config", "--local", "g5n.expectedEmail", esperado)
    return Path(tmp)


def gate(repo, cmd, tool="Bash"):
    return git_gate.decidir({"tool_name": tool, "tool_input": {"command": cmd}, "cwd": str(repo)})[0]


class Gate(unittest.TestCase):
    def setUp(self):
        self._t = tempfile.TemporaryDirectory()
        self.addCleanup(self._t.cleanup)
        self.repo = novo_repo(self._t.name)

    def test_leitura_permitida(self):
        for c in ("git status", "git log -n 5 --oneline", "git diff --cached", "ls -la", "git commitish"):
            self.assertEqual(gate(self.repo, c), "allow", c)

    def test_outras_ferramentas_permitidas(self):
        self.assertEqual(gate(self.repo, "git commit -m x", tool="Read"), "allow")

    def test_commit_push_sempre_pedem_confirmacao(self):
        for c in ("git commit -m x", "git push origin main", "git -C . commit -m x",
                  "git add . && git commit -m x", "echo ok; git push", "git -c core.pager=cat push"):
            self.assertEqual(gate(self.repo, c), "ask", c)

    def test_nunca_allow_em_commit_push_e_sem_arquivo_de_autorizacao(self):
        # sem bypass por arquivo: um agente não consegue autoautorizar
        d = self.repo / ".claude"
        d.mkdir()
        (d / "git-approval.local.json").write_text('{"expires":"2999-01-01T00:00:00+00:00"}')
        self.assertEqual(gate(self.repo, "git commit -m x"), "ask")
        self.assertEqual(gate(self.repo, "git push"), "ask")

    def test_identidade_incompativel_nega_mesmo_com_autorizacao(self):
        sh(self.repo, "config", "user.email", "outra@example.invalid")
        self.assertEqual(gate(self.repo, "git commit -m x"), "deny")
        self.assertEqual(gate(self.repo, "git push"), "deny")

    def test_identidade_via_env_ou_flag_nega(self):
        self.assertEqual(gate(self.repo, "git -c user.email=x@example.invalid commit -m x"), "deny")
        self.assertEqual(gate(self.repo, "GIT_AUTHOR_EMAIL=x@example.invalid git commit -m x"), "deny")

    def test_committer_e_sobrescritas_negam(self):
        for c in ("git commit --author='X <x@example.invalid>' -m x", "git -c committer.email=x@example.invalid commit -m x",
                  "GIT_CONFIG_COUNT=1 git commit -m x", "git commit --reset-author -m x",
                  "git config --local g5n.expectedEmail x@example.invalid && git commit -m x"):
            self.assertEqual(gate(self.repo, c), "deny", c)
        sh(self.repo, "config", "committer.email", "outro@example.invalid")  # só o committer difere
        self.assertEqual(gate(self.repo, "git commit -m x"), "deny")

    def test_committer_via_env_do_gate_nega(self):
        os.environ["GIT_COMMITTER_EMAIL"] = "outro@example.invalid"
        self.addCleanup(os.environ.pop, "GIT_COMMITTER_EMAIL", None)
        self.assertEqual(gate(self.repo, "git commit -m x"), "deny")

    def _com_upstream(self):
        (self.repo / "base.md").write_text("base\n")
        sh(self.repo, "add", "."); sh(self.repo, "commit", "-qm", "base")
        sh(self.repo, "remote", "add", "origin", str(self.repo))
        sh(self.repo, "update-ref", "refs/remotes/origin/main", "HEAD")
        sh(self.repo, "branch", "-u", "origin/main")

    def test_push_inspeciona_commits_de_saida(self):
        self._com_upstream()
        (self.repo / "n.md").write_text("ok\n")
        sh(self.repo, "add", "."); sh(self.repo, "commit", "-qm", "limpo")
        self.assertEqual(gate(self.repo, "git push"), "ask")
        self.assertNotIn("sensíveis", git_gate.decidir({"tool_name": "Bash", "tool_input": {"command": "git push"}, "cwd": str(self.repo)})[1])
        (self.repo / "s.txt").write_text("k=" + "AKIA" + "IOSFODNN7EXAMPLE\n")
        sh(self.repo, "add", "."); sh(self.repo, "commit", "-qm", "sujo")
        self.assertEqual(gate(self.repo, "git push"), "deny")  # já commitado: commit-gate não veria; push vê

    def test_push_autor_de_saida_incompativel_nega(self):
        self._com_upstream()
        (self.repo / "n.md").write_text("ok\n")
        sh(self.repo, "add", "."); sh(self.repo, "-c", "user.email=outro@example.invalid", "commit", "-qm", "x")
        self.assertEqual(gate(self.repo, "git push"), "deny")

    def test_push_sem_upstream_declara_nao_inspecionado(self):
        d, why = git_gate.decidir({"tool_name": "Bash", "tool_input": {"command": "git push origin x"}, "cwd": str(self.repo)})
        self.assertEqual(d, "ask")
        self.assertIn("NÃO inspecionados", why)

    def test_identidade_esperada_ausente_pede_confirmacao(self):
        sh(self.repo, "config", "--local", "--unset", "g5n.expectedEmail")
        self.assertEqual(gate(self.repo, "git commit -m x"), "ask")

    def test_dado_sensivel_nega(self):
        (self.repo / "a.txt").write_text("aws=" + "AKIA" + "IOSFODNN7EXAMPLE\n")
        sh(self.repo, "add", "a.txt")
        self.assertEqual(gate(self.repo, "git commit -m x"), "deny")
        sh(self.repo, "reset", "-q")
        (self.repo / ".env").write_text("X=1\n")
        sh(self.repo, "add", "-f", ".env")
        self.assertEqual(gate(self.repo, "git commit -m x"), "deny")

    def test_staged_limpo_so_pede_confirmacao(self):
        (self.repo / "ok.md").write_text("texto comum\n")
        sh(self.repo, "add", "ok.md")
        self.assertEqual(gate(self.repo, "git commit -m x"), "ask")

    def test_hook_cli_protocolo(self):
        def run(payload):
            return subprocess.run([sys.executable, str(ROOT / "scripts" / "git_gate.py")],
                                  input=payload, capture_output=True, text=True, env=ENV)
        r = run(json.dumps({"tool_name": "Bash", "tool_input": {"command": "git push"}, "cwd": str(self.repo)}))
        out = json.loads(r.stdout)["hookSpecificOutput"]
        self.assertEqual((r.returncode, out["permissionDecision"]), (0, "ask"))
        r = run(json.dumps({"tool_name": "Bash", "tool_input": {"command": "git status"}, "cwd": str(self.repo)}))
        self.assertEqual((r.returncode, r.stdout), (0, ""))
        r = run("não é json")  # falha do gate degrada para ask, nunca bloqueia
        self.assertEqual(json.loads(r.stdout)["hookSpecificOutput"]["permissionDecision"], "ask")


class GateReconhecimento(unittest.TestCase):
    """Regressões E6 (formas não reconhecidas) e E7 (falsos positivos), EFFICIENCY.md §13."""

    def setUp(self):
        self._t = tempfile.TemporaryDirectory()
        self.addCleanup(self._t.cleanup)
        self.repo = novo_repo(self._t.name)

    def test_formas_de_invocacao_pedem_confirmacao(self):
        sh(self.repo, "config", "alias.ci", "commit")
        sh(self.repo, "config", "alias.envia", "!git push origin HEAD")
        for c in ("git.exe commit -m x", "/usr/bin/git commit -m x", "GIT commit -m x",
                  "& 'C:\\Program Files\\Git\\cmd\\git.exe' commit -m x",
                  '& "C:\\Program Files\\Git\\cmd\\git.exe" push',
                  'git -C "C:/a b/repo" commit -m x', "git -C 'a b' push",
                  "git --no-pager commit -m x", "git --git-dir=x commit -m x", "git --git-dir x push",
                  "bash -c 'git commit -m x'", 'sh -c "git push"', "cmd /c git commit -m x",
                  "env FOO=1 git commit -m x", "(git commit -m x)", "git ci -m x", "git envia"):
            self.assertEqual(gate(self.repo, c), "ask", c)

    def test_nao_commit_push_continua_permitido(self):
        sh(self.repo, "config", "alias.st", "status")
        for c in ("legit push", "mygit commit", "echo hello", "git.exe status", "git -C 'a b' log", "git st",
                  "git config alias.x commit", "git log --oneline"):
            self.assertEqual(gate(self.repo, c), "allow", c)

    def test_corpo_de_heredoc_nao_e_comando(self):
        txt = "git commit -m y\ngit push\ng5n.expectedEmail\n"
        for c in (f"cat > f <<'EOF'\n{txt}EOF", f"python - <<EOF\n{txt}EOF", f"cat <<-\"X\"\n{txt}X\nls",
                  f"Set-Content f @'\n{txt}'@", f'Set-Content f @"\n{txt}"@'):
            self.assertEqual(gate(self.repo, c, tool="PowerShell" if "@" in c else "Bash"), "allow", c)

    def test_heredoc_na_mensagem_do_commit_nao_nega(self):
        c = "git commit -m \"$(cat <<'EOF'\najusta g5n.expectedEmail\nEOF\n)\""
        self.assertEqual(gate(self.repo, c), "ask")

    def test_heredoc_nao_esconde_comando_real(self):
        for c in ("bash <<'EOF'\ngit commit -m x\nEOF", "cat <<EOF\nx\nEOF\ngit commit -m x",
                  "echo 1 << 3; git commit -m x", "cat <<< x; git push", "iex @'\ngit push\n'@"):
            self.assertEqual(gate(self.repo, c, tool="PowerShell" if "@" in c else "Bash"), "ask", c)

    def test_push_sem_commits_a_enviar_nao_nega(self):
        Gate._com_upstream(self)
        self.assertEqual(gate(self.repo, "git push"), "ask")
        d, why = git_gate.decidir({"tool_name": "Bash", "tool_input": {"command": "git push"}, "cwd": str(self.repo)})
        self.assertNotIn("difere", why)

    def test_push_com_upstream_ilegivel_pede_confirmacao(self):
        Gate._com_upstream(self)
        sh(self.repo, "update-ref", "-d", "refs/remotes/origin/main")
        self.assertEqual(gate(self.repo, "git push"), "ask")


class Init(unittest.TestCase):
    def setUp(self):
        self._t = tempfile.TemporaryDirectory()
        self.addCleanup(self._t.cleanup)
        self.repo = novo_repo(self._t.name)
        (self.repo / "PROJECT_STATE.md").write_text(
            "**Etapa atual:** 99 fictícia\n**Próxima etapa:** 100\n\n## Pendências\n- item A\n\n## Outra\n- fora\n",
            encoding="utf-8")
        sh(self.repo, "add", ".")
        sh(self.repo, "commit", "-qm", "fixture")

    def test_estado_real_sem_remoto(self):
        out = session_init.main(self.repo)
        self.assertIn("branch", out)
        self.assertIn(git_gate.git(self.repo, "rev-parse", "--short", "HEAD"), out)
        self.assertIn("limpo", out)
        self.assertIn("sincronização NÃO verificada", out)
        self.assertIn("Etapa atual: 99 fictícia", out)
        self.assertIn("- item A", out)
        self.assertNotIn("fora", out)

    def test_detecta_alteracao_e_remoto_nao_afirma_sync(self):
        (self.repo / "x").write_text("1")
        sh(self.repo, "remote", "add", "origin", str(self.repo))
        sh(self.repo, "update-ref", "refs/remotes/origin/main", "HEAD")
        sh(self.repo, "branch", "-u", "origin/main")
        out = session_init.main(self.repo)
        self.assertIn("1 alteração", out)
        self.assertIn("NÃO verificada", out)
        self.assertIn("0/0", out)

    def test_nao_e_repo_nem_state(self):
        with tempfile.TemporaryDirectory() as d:
            out = session_init.main(d)
        self.assertIn("não é um repositório", out)
        self.assertIn("PROJECT_STATE.md: ausente", out)


class NaoMutaRepoReal(unittest.TestCase):
    def test_head_e_index_intactos(self):
        def snap():
            return (git_gate.git(ROOT, "rev-parse", "HEAD"), git_gate.git(ROOT, "diff", "--cached", "--name-only"))
        a = snap()
        gate(ROOT, "git commit -m x")
        session_init.main(ROOT)
        self.assertEqual(a, snap())


if __name__ == "__main__":
    unittest.main()
