# pe-flow-plugin

A [Flow Launcher](https://www.flowlauncher.com/) plugin that surfaces
[`pe`](https://github.com/Shin-R2un/pe) snippets in the launcher.

## What it does

```
Alt+Space  pe cla<Enter>
```

→ shows your `pe` snippets matching `cla` (claude, clawd, …) →
Enter copies the snippet to clipboard → paste anywhere.

The plugin is a thin adapter. All snippet logic — storage, search,
copy — lives in [`pe`](https://github.com/Shin-R2un/pe). The plugin
just translates between Flow Launcher's JSON-RPC and `pe`'s CLI.

## Requirements

- [Flow Launcher](https://www.flowlauncher.com/) (Windows)
- [`pe`](https://github.com/Shin-R2un/pe) on `PATH` — install via Scoop:

  ```powershell
  scoop bucket add shin-r2un https://github.com/Shin-R2un/scoop-bucket
  scoop install shin-r2un/pe
  ```

## Install

Clone or copy this folder into Flow Launcher's plugin directory:

```powershell
cd $env:APPDATA\FlowLauncher\Plugins
git clone https://github.com/Shin-R2un/pe-flow-plugin
```

Restart Flow Launcher (right-click tray icon → *Restart*).

## Usage

Open Flow Launcher (`Alt+Space` by default), type:

```
pe              # → list all snippets
pe cla          # → search snippets containing "cla"
pe claude       # → exact-key match goes to top
```

Press Enter on a result → snippet is copied → paste with `Ctrl+V`.

The `Action Keyword` is `pe` by default. Change it in Flow Launcher's
plugin settings if you want something shorter (e.g. `;`).

## Configuration

The plugin honors `pe`'s storage layout (`~/.pe/pe.json` by default,
`PE_DIR` overrides). To use a synced snippet directory across machines,
set `PE_DIR` system-wide on Windows:

```powershell
[System.Environment]::SetEnvironmentVariable(
  "PE_DIR", "$HOME\sync\pe-snippets", "User"
)
```

(Restart Flow Launcher to pick up env-var changes.)

## License

MIT — see [LICENSE](LICENSE).
