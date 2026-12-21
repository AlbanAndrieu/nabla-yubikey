"""Contrat hors ligne CSR -> certificat -> CA (roadmap-vault-pki, P2), clés de test jetables."""
from __future__ import annotations

import importlib.util
import io
import shutil
import subprocess
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

SOURCE = Path(__file__).resolve().parents[1] / "scripts/workstation/verify-piv-csr-cert-chain.py"
spec = importlib.util.spec_from_file_location("piv_chain", SOURCE)
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)


def sh(*args, cwd):
    subprocess.run(args, cwd=cwd, check=True, capture_output=True)


@unittest.skipUnless(shutil.which("openssl"), "openssl absent")
class PivCsrChain(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls._tmp = tempfile.TemporaryDirectory()
        d = cls.d = Path(cls._tmp.name)
        ec = ("-newkey", "ec", "-pkeyopt", "ec_paramgen_curve:P-256", "-nodes")
        sh("openssl", "req", "-x509", *ec, "-keyout", "ca.key", "-out", "ca.pem",
           "-subj", "/CN=test-ca", "-days", "10", cwd=d)
        sh("openssl", "req", "-x509", *ec, "-keyout", "other.key", "-out", "other.pem",
           "-subj", "/CN=other-ca", "-days", "10", cwd=d)
        sh("openssl", "req", "-new", *ec, "-keyout", "leaf.key", "-out", "leaf.csr",
           "-subj", "/CN=test-leaf", cwd=d)
        sh("openssl", "req", "-new", *ec, "-keyout", "leaf2.key", "-out", "leaf2.csr",
           "-subj", "/CN=test-leaf2", cwd=d)
        (d / "client.ext").write_text("extendedKeyUsage=clientAuth\n")
        (d / "server.ext").write_text("extendedKeyUsage=serverAuth\n")
        (d / "mixed.ext").write_text("extendedKeyUsage=clientAuth,serverAuth\n")
        for csr, out, ext in (("leaf.csr", "leaf.pem", "client.ext"),
                              ("leaf.csr", "leaf-server.pem", "server.ext"),
                              ("leaf.csr", "leaf-mixed.pem", "mixed.ext")):
            sh("openssl", "x509", "-req", "-in", csr, "-CA", "ca.pem", "-CAkey", "ca.key",
               "-CAcreateserial", "-out", out, "-days", "5", "-extfile", ext, cwd=d)

    @classmethod
    def tearDownClass(cls):
        cls._tmp.cleanup()

    def t(self, name):
        return (self.d / name).read_text()

    def test_valid_chain(self):
        self.assertEqual(m.evaluate(self.t("leaf.csr"), self.t("leaf.pem"), self.t("ca.pem")), "OK")

    def test_private_key_refused(self):
        self.assertEqual(m.evaluate(self.t("leaf.csr"), self.t("leaf.pem"),
                                    self.t("ca.pem") + self.t("ca.key")), "PRIVATE_KEY_PRESENT")

    def test_csr_cert_mismatch(self):
        self.assertEqual(m.evaluate(self.t("leaf2.csr"), self.t("leaf.pem"), self.t("ca.pem")),
                         "PUBLIC_KEY_MISMATCH")

    def test_wrong_ca(self):
        self.assertEqual(m.evaluate(self.t("leaf.csr"), self.t("leaf.pem"), self.t("other.pem")),
                         "CHAIN_INVALID")

    def test_server_only_eku_refused(self):
        self.assertEqual(m.evaluate(self.t("leaf.csr"), self.t("leaf-server.pem"), self.t("ca.pem")),
                         "CHAIN_INVALID")

    def test_mixed_forbidden_eku_refused(self):
        self.assertEqual(m.evaluate(self.t("leaf.csr"), self.t("leaf-mixed.pem"), self.t("ca.pem")),
                         "EKU_NOT_ALLOWED")

    def test_garbage(self):
        self.assertEqual(m.evaluate("x", "y", "z"), "CSR_NOT_PEM")
        self.assertEqual(m.evaluate(self.t("leaf.csr"), "y", self.t("ca.pem")), "CERT_UNREADABLE")

    def test_cli(self):
        out = io.StringIO()
        args = ["x", str(self.d / "leaf.csr"), str(self.d / "leaf.pem"), str(self.d / "ca.pem")]
        with redirect_stdout(out):
            self.assertEqual(m.main(args), 0)
        self.assertEqual(out.getvalue().strip(), "PIV_CSR_CHAIN_OK")
        out = io.StringIO()
        with redirect_stdout(out):
            self.assertEqual(m.main(["x", "/nonexistent", args[2], args[3]]), 1)
            self.assertEqual(m.main(["x"]), 1)
        self.assertIn("PIV_CSR_CHAIN_REFUSED:UNREADABLE", out.getvalue())


if __name__ == "__main__":
    unittest.main()
