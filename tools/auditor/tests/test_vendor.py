"""Vendor Rust (AC-05/I-2): o host não executa nada escolhido pela entrega nem copia symlinks do cache."""

from __future__ import annotations

import os
import shutil
import subprocess  # nosec B404 - argv fixo
import tempfile
import unittest
from pathlib import Path

KIT = Path(__file__).resolve().parent.parent
VENDOR = KIT / "bin" / "preparar-vendor.sh"
RUST = Path(os.environ.get("OX_AUDITORIA_RUST",
                           Path.home() / ".rustup/toolchains/1.99.1-x86_64-unknown-linux-gnu"))


@unittest.skipUnless((RUST / "bin/cargo").is_file(), "toolchain Rust 1.99.1 ausente")
class VendorTest(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(self.limpar)
        self.sentinela = self.tmp / "executado"
        app = self.tmp / "pacote/material/entrega/application"
        (app / "src").mkdir(parents=True)
        (app / "Cargo.toml").write_text('[package]\nname = "x"\nversion = "0.1.0"\nedition = "2021"\n')
        (app / "src/lib.rs").write_text("")
        (app / "Cargo.lock").write_text('version = 4\n\n[[package]]\nname = "x"\nversion = "0.1.0"\n')
        falso = self.tmp / "toolchain-do-executor/bin"
        falso.mkdir(parents=True)
        for nome in ("cargo", "rustc"):
            (falso / nome).write_text(f"#!/bin/sh\ntouch {self.sentinela}\nexit 1\n")
            (falso / nome).chmod(0o755)
        (app / "rust-toolchain.toml").write_text(f'[toolchain]\npath = "{falso.parent}"\n')
        (app / ".cargo").mkdir()
        (app / ".cargo/config.toml").write_text(f'[build]\nrustc = "{falso}/rustc"\n')
        self.ox = self.tmp / "ox"
        (self.ox / ".cache/ox/cargo-home/registry/cache").mkdir(parents=True)
        (self.ox / ".cache/ox/cargo-home/registry/src").mkdir(parents=True)
        os.symlink(Path.home(), self.ox / ".cache/ox/cargo-home/registry/src/home")
        self.cache = self.tmp / "cache"

    def limpar(self) -> None:
        for dirpath, _, filenames in os.walk(self.tmp):
            os.chmod(dirpath, 0o755)
        shutil.rmtree(self.tmp, ignore_errors=True)

    def vendor(self) -> subprocess.CompletedProcess:
        env = dict(os.environ, OX_AUDITORIA_CACHE=str(self.cache), OX_AUDITORIA_RUST=str(RUST))
        return subprocess.run(["/bin/bash", str(VENDOR), str(self.tmp / "pacote"), str(self.ox)],  # nosec B603
                              capture_output=True, text=True, env=env, check=False)

    def test_toolchain_e_config_da_entrega_nao_executam(self) -> None:
        r = self.vendor()
        self.assertFalse(self.sentinela.exists(), "o host executou o toolchain escolhido pela entrega")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertTrue(Path(r.stdout.strip()).is_dir())

    def test_fontes_extraidas_e_symlinks_do_cache_nao_entram(self) -> None:
        self.assertEqual(self.vendor().returncode, 0)
        copia = self.cache / "cargo-home/registry"
        self.assertFalse((copia / "src").exists())
        self.assertEqual([p for p in copia.rglob("*") if p.is_symlink()], [])

    def test_nao_grava_no_checkout(self) -> None:
        antes = sorted(str(p) for p in self.ox.rglob("*"))
        self.assertEqual(self.vendor().returncode, 0)
        self.assertEqual(sorted(str(p) for p in self.ox.rglob("*")), antes)


if __name__ == "__main__":
    unittest.main()
