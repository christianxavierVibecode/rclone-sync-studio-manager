<div align="center">

  <img src="assets/rclone-sync-studio-logo.png" alt="Rclone Sync Studio application icon" width="96" height="96" />

# Rclone Sync Studio

**A cross-platform terminal interface for managing Rclone synchronization presets**  
_Manage sync profiles, choose a synchronization direction, tune transfer performance, and keep execution logs — powered by Rclone._

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.8%2B-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python 3.8+" />
  <img src="https://img.shields.io/badge/Rclone-required-2C2C2C?style=flat-square" alt="Rclone required" />
  <img src="https://img.shields.io/badge/Platforms-Windows%20%7C%20Linux%20%7C%20macOS%20%7C%20Termux-4C9A2A?style=flat-square" alt="Cross-platform" />
  <img src="https://img.shields.io/badge/Dependencies-Python%20standard%20library-3776AB?style=flat-square" alt="Python standard library only" />
</p>

</div>

---

## 📸 1. Application Preview

Rclone Sync Studio is a lightweight command-line application that provides an interactive interface for managing Rclone synchronization tasks. Instead of repeatedly typing long Rclone commands, save local and remote paths as reusable presets, select a synchronization strategy, and choose a performance profile from the terminal.

The application is written in Python and uses the Rclone executable installed on the host system. It is designed to run on Windows, Linux, macOS, and Android through Termux.

### Main Menu

![Rclone Sync Studio main menu](assets/main-menu.png)

*Select an existing synchronization preset or add a new one.*

### Synchronization Type

![Synchronization type selection menu](assets/sync-type-menu.png)

*Choose two-way BISYNC, local-to-remote, or remote-to-local synchronization.*

### Performance Mode

![Performance mode selection menu](assets/performance-mode-menu.png)

*Choose LOW, MEDIUM, or HIGH performance settings.*

### Confirmation & Live Progress

![Synchronization confirmation and Rclone progress output](assets/sync-confirmation-and-progress.png)

*Review the selected operation before execution and monitor Rclone's progress.*

---

## 💡 2. Why Rclone Sync Studio? (Problem vs. Solution)

Running Rclone synchronization manually often means remembering long commands, repeatedly entering paths, and keeping track of transfer parameters for different folders.

Rclone Sync Studio provides a reusable terminal workflow:

| Manual Rclone Workflow | Rclone Sync Studio |
| :--- | :--- |
| Re-enter local and remote paths for each task | **Reusable Presets:** store paths in a JSON configuration file. |
| Remember different commands for each sync direction | **Three Sync Strategies:** select BISYNC, local-to-remote, or remote-to-local from a menu. |
| Re-enter tuning flags for every operation | **Performance Profiles:** choose LOW, MEDIUM, or HIGH. |
| Manually organize execution output | **Automatic Logs:** save each run in the `Sync-Log/` directory. |
| Maintain separate scripts for different operating systems | **Cross-Platform Python CLI:** use the same application on Windows, Linux, macOS, and Termux. |

---

## ✨ 3. Key Features

- 🔁 **Three Synchronization Strategies**
  - **Two-way (BISYNC):** synchronize changes between the local directory and the remote path using `rclone bisync`.
  - **Local as Source of Truth:** run `rclone sync <local> <remote>` to make the remote destination match the local source.
  - **Remote as Source of Truth:** run `rclone sync <remote> <local>` to make the local destination match the remote source.
- ⚙️ **Performance Profiles**
  - **LOW:** conservative transfer and bandwidth settings.
  - **MEDIUM:** higher concurrency with `--fast-list`.
  - **HIGH:** higher concurrency, larger buffers, and Google Drive chunk sizing.
  - `--conflict-resolve=newer` is added to MEDIUM and HIGH only when BISYNC is selected.
- 🗂️ **JSON-based Preset Management**
  - Load existing presets from `rclone-sync-studio-data.json`.
  - Add new presets through the interactive menu.
  - Keep local and remote paths reusable across sessions.
  - The configuration format remains compatible with the previous PowerShell-based preset file.
- 📝 **Execution Logging**
  - Create a timestamped log file for each synchronization run.
  - Store logs in `Sync-Log/`.
  - Pass `--log-level=INFO` and `--log-file` to Rclone.
- 🖥️ **Cross-Platform Terminal Interface**
  - ANSI-colored terminal output where supported.
  - Uses Python's standard library; no third-party Python packages are required.
  - Detects the Rclone executable through the system `PATH`.
- ⚠️ **Pre-Execution Confirmation**
  - Displays the selected preset, paths, synchronization direction, and performance mode.
  - Warns that one-way `rclone sync` operations can delete files from the destination.

---

## 🛠️ 4. Tech Stack

| Component | Technology |
| :--- | :--- |
| **Application Language** | Python `3.8+` |
| **Synchronization Engine** | [Rclone](https://rclone.org/) |
| **Terminal Interface** | Python standard library + ANSI escape sequences |
| **Preset Storage** | JSON |
| **Process Execution** | Python `subprocess` |
| **Supported Environments** | Windows, Linux, macOS, Android (Termux) |

---

## 🚀 5. Getting Started

### Prerequisites

- Python `3.8` or newer.
- Rclone installed and available through the system `PATH`.
- The required Rclone remote(s) configured on the device that will run the application.

No third-party Python dependencies are required.

### Installation

Clone or download this repository, then open a terminal in the project directory.

```sh
git clone <YOUR_REPOSITORY_URL>
cd rclone-sync-studio-python
```

> Replace `<YOUR_REPOSITORY_URL>` with the repository URL after publishing the project.

### Run on Windows

```powershell
python rclone_sync_studio.py
```

Or launch the included wrapper:

```powershell
.\rclone-sync-studio.bat
```

### Run on Linux / macOS

```sh
python3 rclone_sync_studio.py
```

Or use the shell wrapper:

```sh
chmod +x rclone-sync-studio.sh
./rclone-sync-studio.sh
```

`chmod +x` grants execute permission to the shell script.

### Run on Android (Termux)

Install Python and Rclone in Termux:

```sh
pkg update
pkg install python rclone
```

Then run the application from its project directory:

```sh
python rclone_sync_studio.py
```

If a preset points to Android shared storage, grant Termux storage access first:

```sh
termux-setup-storage
```

This command requests Android storage access for Termux. Adjust the preset's local path to a directory that exists on the Android device.

---

## 🔄 6. Synchronization Types & Performance Modes

### Synchronization types

| Menu Option | Rclone Command | Source of Truth |
| :--- | :--- | :--- |
| **1 — Two-way (BISYNC)** | `rclone bisync <local> <remote>` | Changes are reconciled between both sides. |
| **2 — Local → Remote** | `rclone sync <local> <remote>` | Local path |
| **3 — Remote → Local** | `rclone sync <remote> <local>` | Remote path |

**Important:** `rclone sync` makes the destination match the source. Files present only in the destination may be deleted. Always verify the selected direction and paths before confirming an operation. BISYNC also propagates changes between both sides; review Rclone's BISYNC documentation before using it with important data.

### Performance modes

| Mode | Parameters |
| :--- | :--- |
| **LOW** | `--checkers=4 --transfers=2 --buffer-size=8M --bwlimit=10M --max-delete=50 --progress` |
| **MEDIUM** | `--fast-list --checkers=12 --transfers=8 --buffer-size=32M --max-delete=200 --progress` |
| **HIGH** | `--fast-list --checkers=32 --transfers=16 --buffer-size=128M --drive-chunk-size=128M --max-delete=500 --progress` |

For MEDIUM and HIGH BISYNC runs, the application additionally passes `--conflict-resolve=newer`.

---

## 📁 7. Project Structure

```text
rclone-sync-studio-python/
├── assets/
│   ├── rclone-sync-studio-logo.png
│   ├── main-menu.png
│   ├── sync-type-menu.png
│   ├── performance-mode-menu.png
│   └── sync-confirmation-and-progress.png
│
├── Sync-Log/
│   └── <timestamped-sync-logs>.log
│
├── rclone_sync_studio.py
├── rclone-sync-studio-data.json
├── rclone-sync-studio.bat
├── rclone-sync-studio.sh
├── README.md
└── .gitignore
```

| File / Directory | Description |
| :--- | :--- |
| `rclone_sync_studio.py` | Main Python application. |
| `rclone-sync-studio-data.json` | Preset configuration containing local and remote paths. |
| `rclone-sync-studio.bat` | Windows launcher. |
| `rclone-sync-studio.sh` | Linux and macOS launcher. |
| `Sync-Log/` | Stores timestamped Rclone execution logs. |
| `assets/` | Application logo and terminal screenshots used in this README. |

---

## 🌐 8. Cross-Device Configuration Notes

Presets are stored in `rclone-sync-studio-data.json`, but local paths are specific to each operating system and device.

For example, a Windows path:

```json
{
  "local": "C:\\Users\\YourName\\Documents\\Project",
  "remote": "remote-name:Backups/Project"
}
```

may need to be changed to an Android Termux path:

```json
{
  "local": "/storage/emulated/0/Documents/Project",
  "remote": "remote-name:Backups/Project"
}
```

Keep in mind:

- Update each preset's `local` path to match the current device.
- Configure the same Rclone remote name on each device where it is needed.
- Rclone remote credentials and configuration are managed by Rclone, not by this application.
- The application stores its data and logs relative to the Python script's location, so it can be launched from another working directory.

---

## 📄 9. License & Author

### License

This project is licensed under the [MIT License](LICENSE).

### Author

**Christian Xavier**

- GitHub: [@christianxavierVibecode](https://github.com/christianxavierVibecode)

<!-- TODO: Add the repository license and author/project links when they are confirmed. -->
