#!/usr/bin/env python3
"""Rclone Sync Studio - cross-platform terminal UI (Python 3.8+)."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

APP_DIR = Path(__file__).resolve().parent
DATA_FILE = APP_DIR / "rclone-sync-studio-data.json"
LOG_DIR = APP_DIR / "Sync-Log"

DEFAULT_CONFIG: Dict[str, Any] = {
    "version": 1,
    "description": "Konfigurasi preset Rclone Sync Studio",
    "presets": [
        {
            "name": "sync-Catatan",
            "local": r"C:\Users\Administrator\Desktop\CATATAN",
            "remote": "GDrive-xavier-vibecode:PersonalFiles/sync-CATATAN",
        },
        {
            "name": "sync-Kuliah",
            "local": r"C:\CostumFiles\KULIAH",
            "remote": "GDrive-xavier-student:UTDI/KULIAH",
        },
    ],
}


class UI:
    """Small ANSI-aware terminal helper; works without third-party packages."""

    @staticmethod
    def color(text: str, code: str) -> str:
        if not sys.stdout.isatty() or os.environ.get("NO_COLOR"):
            return text
        return f"\033[{code}m{text}\033[0m"

    @classmethod
    def cyan(cls, text: str) -> str:
        return cls.color(text, "96")

    @classmethod
    def green(cls, text: str) -> str:
        return cls.color(text, "92")

    @classmethod
    def yellow(cls, text: str) -> str:
        return cls.color(text, "93")

    @classmethod
    def red(cls, text: str) -> str:
        return cls.color(text, "91")

    @staticmethod
    def clear() -> None:
        # ANSI clear works in modern Windows Terminal, PowerShell, Unix terminals,
        # and Termux. Avoid invoking OS-specific `cls`/`clear` commands.
        if sys.stdout.isatty():
            print("\033[2J\033[H", end="", flush=True)

    @staticmethod
    def pause(message: str = "Tekan ENTER untuk kembali") -> None:
        try:
            input(message)
        except (EOFError, KeyboardInterrupt):
            pass


def strip_wrapping_quotes(value: Any) -> str:
    """Remove only one matching pair of legacy wrapping quotes."""
    result = str(value if value is not None else "").strip()
    if len(result) >= 2 and result[0] == result[-1] and result[0] in ("'", '"'):
        result = result[1:-1].strip()
    return result


def load_config() -> Dict[str, Any]:
    if not DATA_FILE.exists():
        save_config(DEFAULT_CONFIG)

    try:
        with DATA_FILE.open("r", encoding="utf-8-sig") as handle:
            config = json.load(handle)
    except (OSError, json.JSONDecodeError) as exc:
        raise RuntimeError(f"Gagal membaca konfigurasi {DATA_FILE}: {exc}") from exc

    if not isinstance(config, dict):
        raise RuntimeError("Format konfigurasi tidak valid: root JSON harus berupa object.")
    presets = config.get("presets", [])
    if presets is None:
        presets = []
    if not isinstance(presets, list):
        raise RuntimeError("Format konfigurasi tidak valid: 'presets' harus berupa array.")
    config["presets"] = presets
    return config


def save_config(config: Dict[str, Any]) -> None:
    DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
    temporary = DATA_FILE.with_suffix(DATA_FILE.suffix + ".tmp")
    with temporary.open("w", encoding="utf-8", newline="\n") as handle:
        json.dump(config, handle, ensure_ascii=False, indent=4)
        handle.write("\n")
    temporary.replace(DATA_FILE)


def read_non_empty(prompt: str) -> str:
    while True:
        try:
            value = input(f"{prompt}: ").strip()
        except (EOFError, KeyboardInterrupt):
            raise
        if value:
            return value
        print(UI.yellow("Input tidak boleh kosong."))


def add_preset() -> None:
    UI.clear()
    print(UI.cyan("=== TAMBAHKAN PRESET ==="))
    config = load_config()
    name = read_non_empty("Nama preset (contoh: sync-Proyek)")

    if any(str(item.get("name", "")).casefold() == name.casefold()
           for item in config["presets"] if isinstance(item, dict)):
        print(UI.red("Nama preset tersebut sudah digunakan."))
        UI.pause()
        return

    local_path = read_non_empty("Path folder lokal")
    remote_path = read_non_empty("Path remote (contoh: remote:folder/tujuan)")
    config["presets"].append({"name": name, "local": local_path, "remote": remote_path})
    save_config(config)
    print("\n" + UI.green(f"Preset '{name}' berhasil disimpan."))
    UI.pause()


def get_mode_options(mode: str, sync_type: str) -> List[str]:
    """Keep the original LOW/MEDIUM/HIGH tuning parameters unchanged."""
    if mode == "LOW":
        return [
            "--checkers=4",
            "--transfers=2",
            "--buffer-size=8M",
            "--bwlimit=10M",
            "--max-delete=50",
            "--progress",
        ]
    if mode == "MEDIUM":
        options = ["--fast-list", "--checkers=12", "--transfers=8",
                   "--buffer-size=32M", "--max-delete=200"]
        if sync_type == "BISYNC":
            options.append("--conflict-resolve=newer")
        options.append("--progress")
        return options
    if mode == "HIGH":
        options = ["--fast-list", "--checkers=32", "--transfers=16",
                   "--buffer-size=128M", "--drive-chunk-size=128M", "--max-delete=500"]
        if sync_type == "BISYNC":
            options.append("--conflict-resolve=newer")
        options.append("--progress")
        return options
    raise ValueError(f"Mode tidak dikenal: {mode}")


def build_rclone_command(preset: Dict[str, Any], mode: str, sync_type: str,
                         log_file: Path) -> List[str]:
    local_path = strip_wrapping_quotes(preset.get("local", ""))
    remote_path = strip_wrapping_quotes(preset.get("remote", ""))
    if not local_path or not remote_path:
        raise ValueError("Preset harus memiliki nilai 'local' dan 'remote'.")

    if sync_type == "BISYNC":
        command, source, destination = "bisync", local_path, remote_path
    elif sync_type == "LOCAL":
        command, source, destination = "sync", local_path, remote_path
    elif sync_type == "REMOTE":
        command, source, destination = "sync", remote_path, local_path
    else:
        raise ValueError(f"Jenis sinkronisasi tidak dikenal: {sync_type}")

    return ["rclone", command, source, destination] + get_mode_options(mode, sync_type) + [
        f"--log-file={log_file}", "--log-level=INFO"
    ]


def invoke_preset_sync(preset: Dict[str, Any], mode: str, sync_type: str) -> None:
    local_path = strip_wrapping_quotes(preset.get("local", ""))
    remote_path = strip_wrapping_quotes(preset.get("remote", ""))
    name = str(preset.get("name", "preset"))

    UI.clear()
    print(UI.cyan("=== KONFIRMASI SINKRONISASI ==="))
    print(f"Preset : {name}")
    print(f"Lokal  : {local_path}")
    print(f"Remote : {remote_path}")
    print(f"Mode   : {mode}")
    print()

    if sync_type == "BISYNC":
        print("Jenis  : Sinkronisasi 2 arah (BISYNC)")
        print(UI.yellow("PERHATIAN: perubahan dan penghapusan pada kedua sisi dapat diterapkan ke sisi lainnya."))
    elif sync_type == "LOCAL":
        print("Jenis  : 1 arah - Lokal sebagai Source of Truth")
        print("Arah   : Lokal -> Remote")
        print(UI.yellow("PERHATIAN: file di remote yang tidak ada di lokal dapat DIHAPUS."))
    else:
        print("Jenis  : 1 arah - Remote sebagai Source of Truth")
        print("Arah   : Remote -> Lokal")
        print(UI.yellow("PERHATIAN: file lokal yang tidak ada di remote dapat DIHAPUS."))

    print(UI.yellow("Pastikan folder lokal, remote, dan konfigurasi rclone sudah benar."))
    try:
        confirmation = input("Jalankan sinkronisasi sekarang? (Y/N): ").strip().upper()
    except (EOFError, KeyboardInterrupt):
        print("\nSinkronisasi dibatalkan.")
        return
    if confirmation not in ("Y", "YES"):
        print("Sinkronisasi dibatalkan.")
        time.sleep(1)
        return

    rclone_path = shutil.which("rclone")
    if not rclone_path:
        print(UI.red("\nrclone tidak ditemukan. Pastikan rclone sudah terpasang dan tersedia di PATH."))
        UI.pause()
        return

    # BISYNC and LOCAL->REMOTE need the local source to exist. For REMOTE->LOCAL,
    # rclone can create the local destination directory itself.
    if sync_type in ("BISYNC", "LOCAL") and not Path(local_path).is_dir():
        print(UI.red(f"\nFolder lokal tidak ditemukan: {local_path}"))
        UI.pause()
        return

    LOG_DIR.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now().astimezone().strftime("%Y-%m-%d_%H-%M-%S")
    safe_name = "".join(ch if ch.isalnum() or ch in "_.-" else "_" for ch in name)
    log_file = LOG_DIR / f"sync_{safe_name}_{timestamp}.log"

    try:
        arguments = build_rclone_command(preset, mode, sync_type, log_file)
    except ValueError as exc:
        print(UI.red(str(exc)))
        UI.pause()
        return
    arguments[0] = rclone_path

    print("\n" + UI.cyan(f"Menjalankan rclone {arguments[1]}..."))
    print(f"Log: {log_file}\n")
    try:
        completed = subprocess.run(arguments, check=False)
        exit_code = completed.returncode
    except OSError as exc:
        print(UI.red(f"Gagal menjalankan rclone: {exc}"))
        UI.pause()
        return

    print()
    if exit_code == 0:
        print(UI.green("Sinkronisasi selesai tanpa error."))
    else:
        print(UI.red(f"Rclone selesai dengan kode keluar: {exit_code}"))
        print(UI.yellow("Periksa file log sebelum mencoba kembali. Jangan langsung menggunakan --resync tanpa memahami dampaknya."))
    print(f"Log tersimpan: {log_file}")
    UI.pause()


def show_preset_mode_menu(preset: Dict[str, Any]) -> None:
    while True:
        UI.clear()
        print(UI.cyan(f"=== {preset.get('name', 'Preset')} ==="))
        print(f"Lokal : {preset.get('local', '')}")
        print(f"Remote: {preset.get('remote', '')}")
        print()
        print(UI.cyan("Pilih jenis sinkronisasi:"))
        print(" [1] Sinkronisasi 2 arah (BISYNC)")
        print(" [2] 1 arah - Lokal sebagai Source of Truth (Lokal -> Remote)")
        print(" [3] 1 arah - Remote sebagai Source of Truth (Remote -> Lokal)")
        print(" [0] Kembali\n")
        choice = input("Pilih jenis sinkronisasi: ").strip()
        sync_types = {"1": "BISYNC", "2": "LOCAL", "3": "REMOTE"}
        if choice == "0":
            return
        if choice not in sync_types:
            print(UI.yellow("Pilihan tidak valid."))
            time.sleep(1)
            continue

        sync_type = sync_types[choice]
        while True:
            UI.clear()
            print(UI.cyan(f"=== {preset.get('name', 'Preset')} ==="))
            labels = {
                "BISYNC": "2 arah (BISYNC)",
                "LOCAL": "Lokal -> Remote",
                "REMOTE": "Remote -> Lokal",
            }
            print(f"Jenis sinkronisasi: {labels[sync_type]}\n")
            print(UI.cyan("Pilih level performa:"))
            print(" [1] LOW")
            print(" [2] MEDIUM")
            print(" [3] HIGH")
            print(" [0] Kembali ke pilihan jenis sinkronisasi\n")
            mode_choice = input("Pilih mode: ").strip()
            modes = {"1": "LOW", "2": "MEDIUM", "3": "HIGH"}
            if mode_choice == "0":
                break
            if mode_choice in modes:
                invoke_preset_sync(preset, modes[mode_choice], sync_type)
                return
            print(UI.yellow("Pilihan tidak valid."))
            time.sleep(1)


def start_app() -> None:
    while True:
        UI.clear()
        print(UI.cyan("========================================"))
        print(UI.cyan("          RCLONE SYNC STUDIO"))
        print(UI.cyan("========================================\n"))
        config = load_config()
        presets = config["presets"]
        if not presets:
            print(UI.yellow("Belum ada preset yang tersimpan."))

        valid_presets: List[Dict[str, Any]] = []
        for item in presets:
            if isinstance(item, dict):
                valid_presets.append(item)
        for index, preset in enumerate(valid_presets, 1):
            print(f" [{index}] {preset.get('name', '(tanpa nama)')}")

        add_choice = len(valid_presets) + 1
        print(f" [{add_choice}] Tambahkan preset")
        print(" [0] Keluar\n")
        choice = input("Pilih menu: ").strip()
        if choice == "0":
            return
        if choice == str(add_choice):
            add_preset()
            continue
        try:
            selected = int(choice)
        except ValueError:
            selected = 0
        if selected < 1 or selected > len(valid_presets):
            print(UI.yellow("Pilihan tidak valid."))
            time.sleep(1)
            continue
        show_preset_mode_menu(valid_presets[selected - 1])


def main() -> int:
    try:
        start_app()
        return 0
    except KeyboardInterrupt:
        print("\nAplikasi dihentikan oleh pengguna.")
        return 130
    except (RuntimeError, OSError, json.JSONDecodeError) as exc:
        print(UI.red(f"\nTerjadi kesalahan pada Rclone Sync Studio:\n{exc}"))
        UI.pause("Tekan ENTER untuk keluar")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
