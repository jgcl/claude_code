"""Roda com: python3 -m unittest discover -s tests"""
import contextlib
import importlib.util
import io
import json
import os
import sqlite3
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

spec = importlib.util.spec_from_file_location("sr", Path(__file__).parent.parent / "skills" / "session-recall" / "session_recall.py")
sr = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sr)


def jl(path, *rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(json.dumps(r) for r in rows) + "\n")


def run(*argv):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        code = sr.main(list(argv))
    return code, out.getvalue()


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        env = {"HOME": str(self.tmp), "SESSION_RECALL_DB": str(self.tmp / "db" / "i.db"),
               "SESSION_RECALL_NOTES_DIR": str(self.tmp / "notes"), "TZ": "UTC"}
        p = mock.patch.dict(os.environ, env)
        p.start()
        self.addCleanup(time.tzset)
        self.addCleanup(p.stop)
        for k in ("XDG_DATA_HOME", "CODEX_HOME", "SESSION_RECALL_SKIP"):
            os.environ.pop(k, None)
        time.tzset()
        self.claude = self.tmp / ".claude/projects/-work-ledger/abc-123.jsonl"
        jl(self.claude,
           {"type": "ai-title", "aiTitle": "Migração do ledger"},
           {"type": "user", "cwd": "/work/ledger", "timestamp": "2026-05-01T10:00:00Z", "message": {"content": "como migrar para postgres?"}},
           {"type": "assistant", "message": {"content": [{"type": "thinking", "thinking": "PENSAMENTO"}, {"type": "text", "text": "Use pg_dump e pg_restore"},
                                                         {"type": "tool_use", "name": "Bash", "input": {"command": "SEGREDO-TOOL"}}]}},
           {"type": "user", "message": {"content": [{"type": "tool_result", "content": "SEGREDO-TOOL"}]}},
           {"type": "user", "isMeta": True, "message": {"content": "META-IGNORADO"}},
           {"type": "user", "message": {"content": "<system-reminder>REMINDER</system-reminder>"}})
        notes = self.tmp / "notes"
        (notes / "Areas/x").mkdir(parents=True)
        (notes / "_index.md").write_text("<!-- formato -->\nAreas/x/nota-redis.md — cache, redis, ttl — Como configurar TTL no Redis\n")
        (notes / "Areas/x/nota-redis.md").write_text("---\ntitle: Redis TTL\n---\n# Redis TTL\n\nconteúdo sobre filas\n")
        (notes / "Areas/MOC-Areas.md").write_text("# MOC ignorado")
        oc = self.tmp / ".local/share/opencode/opencode.db"
        oc.parent.mkdir(parents=True)
        con = sqlite3.connect(oc)
        con.executescript("CREATE TABLE session_v2(id, directory, title, time_created, time_updated);"
                          "CREATE TABLE session_message(session_id, type, seq, data);")
        con.execute("INSERT INTO session_v2 VALUES('ses_1', '/work/infra', 'Cluster', 1777000000000, 1777000001000)")
        con.execute("INSERT INTO session_message VALUES('ses_1', 'user', 1, ?)", (json.dumps({"text": "subir kubernetes local"}),))
        con.execute("INSERT INTO session_message VALUES('ses_1', 'assistant', 2, ?)", (json.dumps({"content": [{"type": "text", "text": "use kind"}]}),))
        con.commit()
        con.close()
        jl(self.tmp / ".codex/sessions/2026/05/01/rollout-2026-05-01T10-00-00-0000aaaa-0000-0000-0000-00000000bbbb.jsonl",
           {"type": "session_meta", "payload": {"id": "0000aaaa-0000-0000-0000-00000000bbbb", "cwd": "/work/api", "timestamp": "2026-05-01T11:00:00Z"}},
           {"type": "session_meta", "payload": {"id": "parent", "cwd": "/work/parent"}},
           {"type": "response_item", "payload": {"type": "message", "role": "user", "content": [{"type": "input_text", "text": "<environment_context>x</environment_context>"}]}},
           {"type": "response_item", "payload": {"type": "message", "role": "user", "content": [{"type": "input_text", "text": "otimizar query do hasura"}]}})


class Tests(Base):
    def test_sync_search_show(self):
        code, out = run("sync")
        self.assertEqual(code, 0)
        for s in ("claude: 1 new", "codex: 1 new", "opencode: 1 new", "note: 1 new"):
            self.assertIn(s, out)
        self.assertIn("1 same", run("sync")[1])  # incremental

        out = run("search", "pg_dump")[1]
        self.assertIn("abc-123", out)
        self.assertIn("cd /work/ledger && claude --resume abc-123", out)
        self.assertIn("2026-05-01 10:00", out)
        self.assertIn("Migração", run("search", "migracao")[1])  # sem acento acha
        for ignored in ("SEGREDO-TOOL", "REMINDER", "META-IGNORADO", "PENSAMENTO", "environment_context"):
            self.assertIn("nada encontrado", run("search", ignored)[1], ignored)
        self.assertIn("opencode -s ses_1", run("search", "kubernetes")[1])
        self.assertIn("codex resume 0000aaaa", run("search", "hasura")[1])
        out = run("search", "ttl redis")[1]
        self.assertIn("Como configurar TTL no Redis", out)
        self.assertIn("nota-redis.md", out)
        self.assertNotIn("MOC", run("search", "ignorado")[1])
        self.assertIn("pg_restore", run("show", "abc")[1])

    def test_update_and_prune(self):
        run("sync")
        with self.claude.open("a") as f:
            f.write(json.dumps({"type": "user", "message": {"content": "agora preciso de zebra"}}) + "\n")
        (self.tmp / "notes/Areas/x/nota-redis.md").unlink()
        self.assertIn("1 updated", run("sync")[1])
        self.assertIn("abc-123", run("search", "zebra")[1])
        self.assertIn("nada encontrado", run("search", "ttl")[1])  # nota sumiu
        self.assertIn("abc-123", run("search", "pg_dump")[1])  # sessão continua

    def test_stats_and_full(self):
        self.assertIn("nunca", run("stats")[1])
        run("sync")
        out = run("stats")[1]
        for s in ("último sync:  20", "claude", "opencode", "note", "sessões sem resumo: 3", "com vetor: 0"):
            self.assertIn(s, out)
        self.assertIn("claude: 1 updated", run("sync", "--full")[1])  # sem --full seria "same"
        self.assertIn("claude: 1 same", run("sync")[1])

    def test_skip_env_does_not_sync(self):
        with mock.patch.dict(os.environ, {"SESSION_RECALL_SKIP": "1"}):
            self.assertEqual(run("sync"), (0, ""))
        self.assertFalse((self.tmp / "db").exists())

    def test_rrf(self):
        self.assertEqual(sr.rrf([1, 2], [2, 3])[0][0], 2)

    def test_vectors_fused(self):
        def fake(texts, **kw):  # eixo 0 = "banco de dados" (título "ledger" conta), eixo 1 = cache
            return [[1.0 if any(w in t.lower() for w in ("ledger", "banco")) else 0.0,
                     1.0 if "redis" in t.lower() else 0.0, 0.01] for t in texts]
        run("sync")
        with mock.patch.object(sr, "embedder", lambda: fake):
            self.assertIn("nada encontrado", run("search", "banco de dados")[1])  # sem vetores: BM25 não casa
            run("sync", "--embed")
            out = run("search", "banco de dados")[1]
        self.assertTrue(out.startswith("1. [claude]"), out)  # só o vetor (do título) achou
        con = sqlite3.connect(os.environ["SESSION_RECALL_DB"])
        self.addCleanup(con.close)
        self.assertEqual(con.execute("SELECT count(*) FROM vecs v JOIN fts f ON f.rowid=v.rowid WHERE f.kind='b'").fetchone()[0], 0)  # corpo não ganha vetor
        self.assertGreater(con.execute("SELECT count(*) FROM vecs").fetchone()[0], 0)

    def test_summarize_needs_yes(self):
        run("sync")
        with mock.patch.object(sr.subprocess, "run", side_effect=AssertionError("não deveria rodar")):
            out = run("summarize", "--all")[1]
        self.assertIn("Nada foi executado", out)
        done = subprocess.CompletedProcess([], 0, stdout="Resumo do pipeline zebra\n", stderr="")
        with mock.patch.object(sr.subprocess, "run", return_value=done) as m:
            run("summarize", "abc", "--yes")
        args, kw = m.call_args
        self.assertIn("claude-sonnet-5-5", args[0])
        self.assertEqual(kw["env"]["SESSION_RECALL_SKIP"], "1")
        self.assertIn("resumo: Resumo do pipeline zebra", run("search", "zebra")[1])
        self.assertEqual(run("show", "abc", "--summary")[1].strip(), "Resumo do pipeline zebra")
        self.assertNotIn("pg_restore", run("show", "abc", "--summary")[1])
        self.assertIn("sem resumo", run("show", "ses_1", "--summary")[1])
        run("sync", "--full")
        self.assertIn("resumo: Resumo do pipeline zebra", run("search", "zebra")[1])  # --full mantém o resumo
        self.assertNotIn("abc-123", run("summarize", "--all")[1])  # já resumida

    def test_summarize_opencode_engine(self):
        run("sync")
        done = subprocess.CompletedProcess([], 0, stderr="", stdout=json.dumps(
            {"type": "text", "part": {"type": "text", "text": "Resumo oc zebra"}}) + "\n")
        with mock.patch.dict(os.environ, {"SESSION_RECALL_SUMMARY_ENGINE": "opencode"}), \
                mock.patch.object(sr.subprocess, "run", return_value=done) as m:
            self.assertIn("opencode --model openrouter/deepseek", run("summarize", "--all")[1])  # plano mostra o motor
            run("summarize", "abc", "--yes")
        argv = m.call_args[0][0]
        self.assertEqual(argv[:2], ["opencode", "run"])
        self.assertIn("--archived", argv)  # fora das listas do OpenCode e do índice
        self.assertIn(sr.PROMPT, m.call_args[1]["input"])  # prompt + transcrição vão no stdin
        self.assertEqual(run("show", "abc", "--summary")[1].strip(), "Resumo oc zebra")

    def test_opencode_archived_not_indexed(self):
        con = sqlite3.connect(self.tmp / ".local/share/opencode/opencode.db")
        con.execute("ALTER TABLE session_v2 ADD COLUMN time_archived")
        con.execute("INSERT INTO session_v2 VALUES('ses_2', '/private/tmp', '', 1778000000000, 1778000001000, 1778000001000)")
        con.execute("INSERT INTO session_message VALUES('ses_2', 'user', 1, ?)", (json.dumps({"text": "arquivadazebra"}),))
        con.commit()
        con.close()
        self.assertIn("opencode: 1 new", run("sync")[1])
        self.assertIn("nada encontrado", run("search", "arquivadazebra")[1])

    def test_codex_hook_summarizes_only_ended_session(self):
        sid = "0000aaaa-0000-0000-0000-00000000bbbb"
        payload = io.StringIO(json.dumps({"hook_event_name": "SessionEnd", "session_id": sid}))
        done = subprocess.CompletedProcess([], 0, stdout="Resumo da consulta Hasura\n", stderr="")
        with mock.patch.dict(os.environ, {"SESSION_RECALL_SUMMARY_ENGINE": "codex"}), \
                mock.patch.object(sr.subprocess, "run", return_value=done) as m, \
                mock.patch.object(sys, "stdin", payload):
            run("sync", "--quiet", "--hook")
        m.assert_called_once()
        argv = m.call_args[0][0]
        self.assertEqual(argv[:2], ["codex", "exec"])
        self.assertIn("gpt-6-luna", argv)
        self.assertIn("--ephemeral", argv)
        self.assertEqual(m.call_args[1]["env"]["SESSION_RECALL_SKIP"], "1")
        self.assertIn("otimizar query do hasura", m.call_args[1]["input"])
        self.assertEqual(run("show", sid, "--summary")[1].strip(), "Resumo da consulta Hasura")
        self.assertIn("sem resumo", run("show", "abc", "--summary")[1])

    def test_hook_summarizes_ended_session(self):
        done = subprocess.CompletedProcess([], 0, stdout="Resumo auto zebra\n", stderr="")
        payload = lambda: io.StringIO(json.dumps({"session_id": "abc-123"}))
        with mock.patch.object(sr.subprocess, "run", side_effect=AssertionError("sessão curta não gasta token")), mock.patch.object(sys, "stdin", payload()):
            run("sync", "--quiet", "--hook")
        fake = lambda: (lambda texts, **kw: [[1.0, 0.0] for _ in texts])
        with mock.patch.object(sr, "MIN_AUTO_CHARS", 0), mock.patch.object(sr, "embedder", fake), mock.patch.object(sr.subprocess, "run", return_value=done) as m, mock.patch.object(sys, "stdin", payload()):
            run("sync", "--quiet", "--hook", "--embed")
        con = sqlite3.connect(os.environ["SESSION_RECALL_DB"])
        self.addCleanup(con.close)
        self.assertEqual(con.execute("SELECT count(*) FROM fts f JOIN vecs v ON v.rowid=f.rowid WHERE f.kind='s'").fetchone()[0], 1)  # resumo recém-criado já tem vetor
        self.assertEqual(m.call_count, 1)
        self.assertIn("claude-sonnet-5-5", m.call_args[0][0])
        self.assertEqual(m.call_args[1]["env"]["SESSION_RECALL_SKIP"], "1")
        with mock.patch.object(sr, "embedder", fake):  # há vetores: a busca embeda a consulta
            self.assertIn("resumo: Resumo auto zebra", run("search", "zebra")[1])


if __name__ == "__main__":
    unittest.main()
