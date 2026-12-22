"""Contrat hors ligne expiration/révocation (roadmap-vault-pki, P3), clés de test jetables."""
from __future__ import annotations

import importlib.util
import io
import shutil
import subprocess
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

SOURCE = Path(__file__).resolve().parents[1] / "scripts/workstation/check-piv-cert-lifecycle.py"
spec = importlib.util.spec_from_file_location("piv_life", SOURCE)
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)


def sh(*args, cwd):
    subprocess.run(args, cwd=cwd, check=True, capture_output=True)


CNF = """[ca]
default_ca=CA_default
[CA_default]
database=index.txt
unique_subject=no
new_certs_dir=.
serial=serial.txt
crlnumber=crlnumber.txt
default_md=sha256
default_days=30
default_crl_days=5
policy=pol
copy_extensions=none
[pol]
commonName=supplied
[v3]
extendedKeyUsage=clientAuth
"""


@unittest.skipUnless(shutil.which("openssl"), "openssl absent")
class CertLifecycle(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls._tmp = tempfile.TemporaryDirectory()
        d = cls.d = Path(cls._tmp.name)
        (d / "ca.cnf").write_text(CNF)
        (d / "index.txt").write_text("")
        (d / "serial.txt").write_text("1000\n")
        (d / "crlnumber.txt").write_text("01\n")
        ec = ("-newkey", "ec", "-pkeyopt", "ec_paramgen_curve:P-256", "-nodes")
        sh("openssl", "req", "-x509", *ec, "-keyout", "ca.key", "-out", "ca.pem",
           "-subj", "/CN=test-ca", "-days", "400", cwd=d)
        for name, days in (("ok", 90), ("j60", 50), ("j30", 20), ("j7", 5), ("revoked", 90)):
            sh("openssl", "req", "-new", *ec, "-keyout", f"{name}.key", "-out", f"{name}.csr",
               "-subj", f"/CN=test-{name}", cwd=d)
            sh("openssl", "ca", "-batch", "-config", "ca.cnf", "-cert", "ca.pem", "-keyfile", "ca.key",
               "-in", f"{name}.csr", "-out", f"{name}.pem", "-days", str(days),
               "-extensions", "v3", "-notext", cwd=d)
        sh("openssl", "ca", "-config", "ca.cnf", "-cert", "ca.pem", "-keyfile", "ca.key",
           "-revoke", "revoked.pem", cwd=d)
        sh("openssl", "ca", "-config", "ca.cnf", "-cert", "ca.pem", "-keyfile", "ca.key",
           "-gencrl", "-out", "ca.crl", cwd=d)
        # Certificat déjà expiré : fenêtre de validité passée.
        sh("openssl", "ca", "-batch", "-config", "ca.cnf", "-cert", "ca.pem", "-keyfile", "ca.key",
           "-in", "ok.csr", "-out", "expired.pem", "-startdate", "20200101000000Z",
           "-enddate", "20200102000000Z", "-extensions", "v3", "-notext", cwd=d)

    @classmethod
    def tearDownClass(cls):
        cls._tmp.cleanup()

    def t(self, name):
        return (self.d / name).read_text()

    def test_expiry_states(self):
        for name, state in (("ok", "OK"), ("j60", "J-60"), ("j30", "J-30"),
                            ("j7", "J-7"), ("expired", "EXPIRED")):
            self.assertEqual(m.evaluate(self.t(f"{name}.pem")), state, name)

    def test_revoked_refused(self):
        self.assertEqual(m.evaluate(self.t("revoked.pem"), self.t("ca.pem"), self.t("ca.crl")), "REVOKED")

    def test_not_revoked_with_crl(self):
        self.assertEqual(m.evaluate(self.t("ok.pem"), self.t("ca.pem"), self.t("ca.crl")), "OK")
        self.assertEqual(m.evaluate(self.t("j7.pem"), self.t("ca.pem"), self.t("ca.crl")), "J-7")

    def test_private_key_and_garbage(self):
        self.assertEqual(m.evaluate(self.t("ok.pem"), self.t("ca.pem") + self.t("ca.key"), self.t("ca.crl")),
                         "PRIVATE_KEY_PRESENT")
        self.assertEqual(m.evaluate("garbage"), "CERT_UNREADABLE")

    def test_subject_text_does_not_prove_revocation(self):
        with patch.object(m, "expiry_state", return_value="OK"), patch.object(
                m, "_openssl", return_value=(0, "CN = revoked-fixture\ncert.pem: OK\n")):
            self.assertEqual(m.evaluate("public", "ca", "crl"), "OK")
        with patch.object(m, "expiry_state", return_value="OK"), patch.object(
                m, "_openssl", return_value=(2, "CN = revoked-fixture\nerror 20 at 0 depth lookup: unable to get local issuer certificate\n")):
            self.assertEqual(m.evaluate("public", "ca", "crl"), "CHAIN_INVALID")

    def test_checkend_execution_error_is_not_expiration(self):
        # Code d'erreur OpenSSL, commande absente ou processus tué : jamais une échéance.
        for code in (2, 127, -9):
            with self.subTest(code=code), patch.object(m, "_openssl", side_effect=[(0, ""), (code, "")]):
                self.assertEqual(m.expiry_state("public.pem"), "CERT_UNREADABLE")

    def test_cli_exit_codes(self):
        out = io.StringIO()
        with redirect_stdout(out):
            self.assertEqual(m.main(["x", str(self.d / "ok.pem")]), 0)
            self.assertEqual(m.main(["x", str(self.d / "j7.pem")]), 1)
            self.assertEqual(m.main(["x", str(self.d / "revoked.pem"), str(self.d / "ca.pem"),
                                     str(self.d / "ca.crl")]), 1)
            self.assertEqual(m.main(["x", "/nonexistent"]), 1)
        self.assertEqual(out.getvalue().split(), ["PIV_CERT_LIFECYCLE:OK", "PIV_CERT_LIFECYCLE:J-7",
                                                  "PIV_CERT_LIFECYCLE:REVOKED",
                                                  "PIV_CERT_LIFECYCLE:UNREADABLE"])


if __name__ == "__main__":
    unittest.main()
