# dotfiles

Minimal configs for Neovim, tmux, Alacritty, mise, zsh and Claude Code,
plus the steps to set up a development machine from a fresh Debian 13
(trixie) install.

```
nvim/        Neovim 0.12+ config (native vim.pack, LSP via Mason)
tmux/        tmux config, no plugin manager
alacritty/   terminal config
mise/        global tool versions (Neovim, Node, Go, Java, CLI tools, Codex, Quint)
zsh/         shell config sourced from ~/.zshrc (Debian and macOS)
claude/      global CLAUDE.md, status line and sandbox image for Claude Code
             (plus the brl plugin marketplace, set in ~/.claude/settings.json)
bin/         helper scripts, added to PATH by the zsh config
hermes/      scripts for Hermes Agent's cron jobs (mba), copied to ~hermes
hosts/       per-machine hardware profiles used by devenv-setup
starship/    prompt config
brl-stocks/  watchlist for brl-stocks, linked as ~/.config/brl-stocks
sddm/        login screen theme (devenv), copied to /usr/share/sddm/themes
desktop/     desktop theme (devenv): LXQt theme, xfwm4 and wallpaper generators
fontconfig/  color emoji fallback, linked into ~/.config/fontconfig/conf.d
x11/         XCompose (' + c = ç), linked as ~/.XCompose
```

## Quick start

### 1. Before installing

- Image: Debian 13 netinst (amd64).
- New machine: create its SSH key from a machine that's already set up:
  `devenv-keys new <hostname>` (see [SSH keys](#ssh-keys)).
- Network: plug in a cable (USB Ethernet or phone USB tethering) if the
  Wi-Fi needs a non-free driver (MacBook Air).
- Check the machine's row in the [table](#machines).

### 2. Installer

Screen by screen:

- **Boot menu:** *Install*. If the machine needs a kernel option (MacBook
  Air: `intel_iommu=off`), press `e`, add it at the end of the `linux`
  line after the `---`, then `Ctrl+X`.
- **Language:** English.
- **Location:** other → South America → Brazil.
- **Locale:** `en_US.UTF-8`.
- **Keyboard:** American English (Inspiron, Legion and XPS: Brazilian, ABNT2).
- **Network interface:** the cable (Wi-Fi may not be listed).
- **Hostname:** from the [table](#machines) (`l5i`, `insp`, `mba`, `t1g`,
  `xps`).
- **Domain name:** empty.
- **Root password:** set one.
- **Full name / username:** your name / `lucattelli`.
- **Time zone:** São Paulo.
- **Partitioning:** Guided, use entire disk → All files in one partition.
  Inspiron (two SSDs): pick the 1 TB one; leave the M.2 (~512 GB) for
  snapshots. Legion (two SSDs): pick the larger one; leave the other for
  snapshots.
- **Mirror:** Brazil → `deb.debian.org`.
- **Popularity contest:** No.
- **Software selection:**
  - [x] Debian desktop environment
  - [ ] GNOME (selected by default, uncheck it)
  - [x] LXQt
  - [x] SSH server
  - [x] standard system utilities
- **Missing firmware prompt** (e.g. Broadcom Wi-Fi): continue without it.
- **XPS (and other hardware newer than Debian 13's kernel):** the first boot
  stops at a text screen after `Started sddm.service`, because the 6.12
  kernel has no driver for the GPU. Reboot, press `e` in GRUB, add
  `systemd.unit=multi-user.target` at the end of the `linux` line and press
  `Ctrl+X` to get a text login. Run the three parts of the bootstrap
  separately (`wget -qO /tmp/b …/devenv-bootstrap`, then
  `su - -c "sh /tmp/b $USER"`, then
  `sg sudo -c ~/the-2026-dev-env/bin/devenv-setup`), or SSH in from another
  machine (`ssh lucattelli@xps.local`) and paste the full command. Answer `n`
  to the GitHub login and run `gh auth login` after the reboot: the
  backports kernel brings the desktop up.

### 3. First boot: bootstrap and setup

Log in as your user, open a terminal and run:

```sh
wget -qO /tmp/devenv-bootstrap https://raw.githubusercontent.com/lucattelli/the-2026-dev-env/main/bin/devenv-bootstrap && su - -c "sh /tmp/devenv-bootstrap $USER" && sg sudo -c ~/the-2026-dev-env/bin/devenv-setup
```

- Asks for the **root** password, installs `sudo` and `git`, adds you to
  the `sudo` group and clones this repo into `~/the-2026-dev-env`.
- Then starts `devenv-setup` as you, through `sg sudo` so the `sudo` group
  is already active (no logout needed).
- `devenv-setup` asks for **your** password once. Near the end it asks:
  - git name and email (first run only);
  - **Restore SSH keys from Bitwarden?** Yes logs in to Bitwarden (email,
    master password, 2FA) and runs `devenv-keys`; the repo remote then
    switches to SSH by itself;
  - **Log in to the GitHub CLI?** Yes opens the browser.
- Ends with a numbered list of **only what is still pending** on this
  machine. A typical first run:
  - Reboot, with the reason (new kernel, drivers, groups, locale…).
  - Connect to Wi-Fi (MBA, after the reboot loads the driver).
  - Log in: `claude`, `codex`.
  - Open `nvim` once.
  - Run `devenv-check`.
- Re-run `devenv-setup` after the reboot. On a finished machine it ends with
  "Nothing left to do by hand".

To confirm a machine is set up, run `devenv-check` in a new terminal. It
reads the same host profile and prints one line per item: `ok`, `FAIL`
(something `devenv-setup` should have done; re-run it) or `todo` (a manual
step not done yet, such as a login). It's read-only and needs no sudo.

Without the bootstrap script, the same by hand:

```sh
su - -c "apt install -y sudo git && usermod -aG sudo $USER"
git clone https://github.com/lucattelli/the-2026-dev-env ~/the-2026-dev-env
sg sudo -c ~/the-2026-dev-env/bin/devenv-setup   # or reboot first, then run it directly
```

`devenv-setup` is safe to re-run. It changes only what differs from the
expected state, and moves existing configs aside (`*.bak-<date>`) instead of
deleting them. The sections after the machine table document what it does,
step by step.

## macOS (MacBook Air M5)

The Mac runs macOS, set up to match the Linux machines as closely as macOS
allows. `devenv-setup` runs `bin/devenv-setup-macos` there, `devenv-check`
runs `bin/devenv-check-macos`, and `devenv-update` and `devenv-keys` work
as they are. The profile is `hosts/mba5.sh` (`OS=macos`).

From scratch, in Terminal:

```sh
xcode-select --install        # Command Line Tools (git); wait for it
git clone https://github.com/lucattelli/the-2026-dev-env ~/the-2026-dev-env
~/the-2026-dev-env/bin/devenv-setup mba5
```

The first run sets the host name (`scutil` `HostName` and `LocalHostName`)
to `mba5`; later runs need no argument.

What is the same as on Linux: zsh with the repo's `zsh/zshrc`, mise and
every tool in `mise/config.toml`, uv, rustup, Neovim, tmux, Alacritty, the
Claude Code settings and the brl plugin, Codex, opencode, `llm`, git
signing with SSH, keys from Bitwarden.

What differs, and why:

- Packages come from Homebrew (formulae and casks) instead of APT and
  Flatpak. The GNU `coreutils`, `sed`, `grep` and `find` are installed and
  put first on `PATH` by the zsh config, so commands behave as on Linux.
- Alacritty comes from its GitHub release: Homebrew disabled its cask (the
  app isn't signed by Apple). Update it by deleting
  `/Applications/Alacritty.app` and running `devenv-setup`. Its per-machine
  file also makes the Option keys act as Alt (fzf's `Alt+C`).
- Docker is OrbStack (a Linux VM). Containers get no GPU, so local AI runs
  natively on the GPU (Metal): the Ollama app (port 11434) and
  `llama-server` for llama.vim (port 8012), kept running by a launchd agent
  (`~/Library/LaunchAgents/dev.the-2026-dev-env.llama-fim.plist`, log in
  `~/Library/Logs/llama-fim.log`).
- Snapshots: Time Machine instead of Timeshift. `devenv-update` takes a local
  snapshot (`tmutil localsnapshot`) before updating; the backup disk is set
  by hand.
- ssh also keeps the key passphrase in the Keychain (`UseKeychain yes`).
- No LXQt: shortcuts, the main menu, brightness, DPI and the keyboard layout
  are macOS's own.
- Making Firefox the default browser needs a confirmation in macOS, so it is
  a manual step (Firefox > Settings > General > Make Default).

What it replaces is moved to `~/.devenv-old/<date>/`, never deleted:
oh-my-zsh and its `~/.zshrc`, Neovim installed by hand in `~/.neovim`, Node
unpacked into `~/.local` (with its global npm packages), the old Claude Code
status line script. Homebrew's `go` and `openjdk` are uninstalled (mise has
them). Apps already in `/Applications` that were installed by hand (e.g.
Dropbox, Ollama) are left as they are.

## Locale and keyboard

Set by `devenv-setup` on every machine:

- Messages in English (`en_US.UTF-8`).
- Formats from `pt_BR`: numbers (1.234,56), dates (12/10/2026), currency
  (R$), A4 paper, metric units.
- Keyboard `us`, variant `intl` (dead keys): `'` + `a` = `á`, `'` + `c` =
  `ç`, `~` + `a` = `ã`, `'` + space = `'`. Same for `"`, `` ` ``, `~`, `^`.
- `'` + `c` gives `ć` in the default compose table; `x11/XCompose` (linked
  as `~/.XCompose`) changes it to `ç`. Applies from the next login.
- Brightness keys: LXQt has no shortcut for them by default; the setup binds
  `XF86MonBrightnessUp/Down` to `devenv-brightness up/down`.
  It reads the panel's range from `/sys/class/backlight/*/max_brightness`
  and moves on a 3% grid, never below 1%, on any machine, showing the new
  level in a notification like the volume keys. A udev rule and
  the `video` group let it write without root (from the next login).
- The microphone mute key (`XF86AudioMicMute`, F4 on the XPS) toggles the
  default input's mute (`pactl set-source-mute @DEFAULT_SOURCE@ toggle`):
  LXQt's volume widget handles only the speaker keys.
- Super (Windows) key alone opens the LXQt main menu (instead of `Alt+F1`).
- These shortcuts are set by `devenv-shortcuts` through the LXQt shortcut
  daemon's D-Bus API, which applies and saves them; editing
  `globalkeyshortcuts.conf` by hand doesn't reach panel actions. It needs
  the desktop session, so after a text-console setup run it from a desktop
  terminal (the setup lists it).
- HiDPI screens: a profile can set `SCREEN_DPI` (XPS: 144, i.e. 150%; T1g: 168, i.e. 175%); the
  setup writes `Xft.dpi` to `~/.Xresources`, and the same scale for the
  login screen to `/etc/sddm.conf.d/devenv-hidpi.conf`. X11 assumes 96 otherwise.
- Login screen: the repo's own SDDM theme, `sddm/devenv`, in the
  desktop's Ardósia palette (see Desktop look below). It shows the desktop
  wallpaper, a clock, the user and a password field with a lavender sign-in
  button, and the session and Suspend / Restart / Shut down at the bottom.
  Text in Inter (`fonts-inter`). The wallpaper is copied next to the theme
  as `background.png`. The setup copies it to `/usr/share/sddm/themes/devenv`
  (the `sddm` user can't read the home directory) and selects it in
  `/etc/sddm.conf.d/devenv-theme.conf`. Try a change without logging out:
  `sddm-greeter-qt6 --test-mode --theme ~/the-2026-dev-env/sddm/devenv`.
- Desktop look: one dark, minimal theme, "devenv", on every machine. The
  Ardósia palette: background `#15151b`, surface `#1e1e27`, line
  `#2b2b37`, muted text `#9c9aae`, text `#e7e6ef`, and lavender `#9d8cff`
  only on selection, focus and the active window. Inter for text,
  Papirus-Dark icons, the Breeze cursor. The setup applies:
  - LXQt (panel, menu, notifications, runner): `desktop/theme`, linked to
    `~/.local/share/desktop/themes/devenv`. It is LXQt's own "dark" theme
    (LGPL-2.1, from lxqt-themes 2.1) recolored, with a few overrides at the
    end of each `.qss`;
  - Qt apps: the Fusion style with the palette, in `~/.config/lxqt/lxqt.conf`;
  - window borders: an xfwm4 theme drawn by `desktop/make-xfwm4-theme.py` at the
    machine's scale (`SCREEN_DPI` / 96), because xfwm4 doesn't scale themes.
    Title centered in Inter Medium, buttons as dots on the right (lavender
    close, gray minimize and maximize; the symbol shows on hover). Set
    through xfconf, so it needs the desktop session; from a text console
    the setup lists it for later;
  - GTK: Adwaita-dark (its colors are built in). GTK 4 / libadwaita apps
    also get the palette from `desktop/gtk-4.0.css`;
  - wallpaper: `desktop/make-wallpaper.py`, the background with two soft
    glows, in `~/.local/share/backgrounds/devenv.png`.

  Generated files are redone when their generator changes. To change a
  color, edit it in the files above and re-run `devenv-setup`; LXQt picks
  up `lxqt.conf` changes live, the cursor from the next login.
  Alacritty's font size is per machine too: `TERMINAL_FONT_SIZE` (default
  8; XPS and T1g 12), written to `~/.config/alacritty-host.toml`, which
  `alacritty.toml` imports.
- A profile can override the keyboard with `KEYBOARD_MODEL`,
  `KEYBOARD_LAYOUT` and `KEYBOARD_VARIANT` (empty = the layout's default).
- `BATTERY_CONSERVATION=yes` (Legion) turns on Lenovo's conservation mode,
  which stops charging at about 60%, for a laptop that stays on AC power
  (`ideapad_laptop`'s `conservation_mode`, set again at every boot by
  `/etc/tmpfiles.d/devenv-battery-conservation.conf`).
- `BLUETOOTH=off` (Legion) blocks the Bluetooth radio (the block survives
  reboots) and stops bluetoothd. Every other machine unblocks it.
- `NVIDIA_PERSISTENCE=yes` (Legion) runs nvidia-persistenced, so the driver
  stays initialised and a GPU container doesn't wait for the card to wake
  up. The card still idles at its lowest power state.
- `FIREWALL=lan` (Legion) turns ufw on: nothing comes in but SSH and mDNS
  from the home network (`LAN_SUBNET` in `lan.sh`). Apps reach the outside
  through Cloudflare Tunnel, which connects outwards. Docker's published
  ports (`-p`) bypass ufw, so publish them to `127.0.0.1` only.
- `SCREEN_OFF=<minutes>` (mba: 30) turns the screen off (DPMS: panel and
  backlight) after that long without input; `SCREENSAVER=<minutes>` (mba:
  10) starts XScreenSaver's animation before that (default: same as
  `SCREEN_OFF`). At the login screen the X server's timers do it
  (`/etc/X11/xorg.conf.d/10-devenv-screen-off.conf`); in the session
  XScreenSaver switches those off and takes over, so setup writes the same
  times into `~/.xscreensaver` (`timeout`, `dpmsEnabled`, `dpmsOff`…), leaving
  the rest of that file (mode, chosen animations) alone. Any key or the
  touchpad wakes it.
- `TOUCHSCREEN=off` (XPS) makes X ignore the touchscreen, from the login
  screen on (`/etc/X11/xorg.conf.d/40-devenv-touchscreen-off.conf`: any
  device marked as a touchscreen, plus the XPS's panel by name). To use it
  for one session: `xinput enable "<device>"`.
- `MIDDLE_BUTTON=left` (T1g, Legion) makes the built-in touchpad's and TrackPoint's
  middle button a left click (`/etc/X11/xorg.conf.d/40-devenv-middle-button.conf`),
  so a stray press doesn't close windows from the taskbar (LXQt closes on
  middle click) or paste. TrackPoint scrolling still works, and external
  mice keep their middle button. To try a map without logging out:
  `xinput set-button-map "<device>" 1 1 3` (names from `xinput list`).
  The Inspiron and the XPS have ABNT2 keyboards: `abnt2`, `br`, default variant.

## Machines

Hardware choices live in `hosts/<hostname>.sh`. Everything else is the same
on every machine.

| Hostname | Machine | Kernel | GPU driver | Notes |
| --- | --- | --- | --- | --- |
| `l5i` | Lenovo Legion 5 (RTX 2060) | stable | NVIDIA repo (590+) | discrete mode, ABNT2, snapshots on the second SSD, always on (lid closed on AC), GPU in containers without local AI |
| `insp` | Dell Inspiron 7580 (MX150) | stable | Debian 550 | hybrid, `prime-run` |
| `mba` | MacBook Air 11" 2014 (4 GB) | stable | none | Broadcom Wi-Fi, zram, Docker on demand, `intel_iommu=off`, always on (lid closed on AC), Hermes Agent |
| `t1g` | ThinkPad T1g (RTX 5070) | backports | NVIDIA repo (590+) | hybrid, local AI, sound firmware from sof-bin, 175% scale |
| `xps` | Dell XPS 13 2026 (Ultra 7 355) | backports | none | Mesa and firmware from backports, sound firmware from sof-bin, ABNT2, 150% scale, Panel Replay off (screen glitches), speaker tuning alias, text-mode first boot |
| `mba5` | MacBook Air M5 | macOS | Apple (Metal) | see [macOS](#macos-macbook-air-m5) |

Why two kernel tracks: older machines are fully supported by Debian's 6.12
kernel and gain nothing from a newer one (on the MacBook, newer kernels tend
to break the Broadcom driver). The T1g and the XPS are too new for it. And
no single NVIDIA driver covers every GPU: Debian's 550 doesn't support
Blackwell (RTX 50), and NVIDIA's 590+ repo doesn't support Pascal (MX150).
The Legion's Turing card works with both; it uses NVIDIA's repo because
current llama.cpp CUDA images need a newer CUDA than Debian's 550 offers.

The MacBook Air's SSD only shows up with `intel_iommu=off`. At the
installer's boot menu, press `e` and add it at the end of the `linux` line,
after the `---`, so the installer also keeps it for the installed system.
`devenv-setup` then pins it in `/etc/default/grub.d/devenv.cfg` through the
profile's `KERNEL_PARAMS`.

On a hybrid machine the Intel GPU drives the desktop; run a program on the
NVIDIA GPU with `prime-run <command>`.

### LXQt settings

`~/.config/lxqt` stays each machine's own: LXQt writes its panel, shortcut
and power settings there. The repo sets what should be the same everywhere
from outside: the shortcuts through `devenv-shortcuts`, the look through
`devenv-setup` (see Desktop look), and the panel's quick launch buttons:
file manager, Alacritty, Firefox, FeatherPad, in that order
(`desktop/quicklaunch.py` sets only that plugin's buttons in `panel.conf`
and restarts the panel; a button added by hand goes away on the next run). An earlier plan to version the whole
directory here as `lxqt/` was dropped; the setup now repairs a machine
where `~/.config/lxqt` still links into the repo, restoring the newest
`~/.config/lxqt.bak-*`.

If you only want the configs on a machine that is already set up, skip to
[Dotfiles](#4-dotfiles).

## 1. Base system

### sudo

Debian is installed with a root password, so the installer leaves out the
`sudo` package and your user is not in the `sudo` group. As root, add both
(plus `git`, needed to clone this repo):

```sh
su - -c "apt install -y sudo git && usermod -aG sudo <your-user>"
```

Log out and back in. `devenv-setup` checks for both and stops with this
command if either is missing.

### APT sources

Convert the sources to the deb822 format:

```sh
sudo apt modernize-sources
```

Edit `/etc/apt/sources.list.d/debian.sources`:

- In every block, set `Components: main contrib non-free non-free-firmware`.
- In the `deb.debian.org` block that has `trixie-updates`, add
  `trixie-backports` to the `Suites:` line.
- Keep `trixie-security` only in the `security.debian.org` block.

Then update everything:

```sh
sudo apt update && sudo apt full-upgrade
```

### Firmware and security updates

```sh
sudo apt install fwupd unattended-upgrades
```

### Base packages

```sh
sudo apt install build-essential git curl wget pkg-config libssl-dev \
  ripgrep fd-find fzf bat tmux jq btop xclip unzip \
  zsh zsh-autosuggestions zsh-syntax-highlighting
```

## 2. Git and GitHub

```sh
git config --global user.name "Your Name"
git config --global user.email "you@example.com"
git config --global init.defaultBranch main
```

### SSH keys

Each machine has its own SSH key, kept in Bitwarden and registered on GitHub
once. Keys live in a Bitwarden folder named `ssh`, as secure notes:

- Item name: `<hostname>-<purpose>` for one machine (`l5i-github`), or
  `all-<purpose>` for every machine (`all-tilde`).
  The tilde.club key is `all-tilde`, with fields `id_rsa_tildeclub` and
  `id_rsa_tildeclub.pub`; where it exists, `devenv-setup` adds a
  `Host tilde.club` entry to `~/.ssh/config` so `ssh tilde.club` just works.
- One hidden field per file in `~/.ssh`: the field name is the file name
  (`id_ed25519`, `id_ed25519.pub`), the value is the file content. Field
  names must be unique across a machine's items.

On a reinstalled machine, restore its keys (needs `bw`, installed by mise in
step 4, and `jq`). Existing files are never overwritten:

```sh
devenv-keys
ssh -T git@github.com
```

For a new machine, create its key **before installing**, from any machine
that's already set up:

```sh
devenv-keys new <hostname>      # e.g. devenv-keys new insp
```

It asks for a passphrase, stores the key in Bitwarden as `<hostname>-github`
(written through the CLI, so line breaks survive) and adds the public key on
GitHub as both an *Authentication Key* and a *Signing Key* (it asks `gh` for
the extra scopes the first time). Nothing is left on the machine you ran it
on.

Sign commits with the key:

```sh
git config --global gpg.format ssh
git config --global user.signingkey ~/.ssh/id_ed25519.pub
git config --global commit.gpgsign true
```

## 3. Language toolchains

Don't use the APT versions of fast-moving runtimes. Each toolchain lives in
the user's home, independent of the system.

- **mise** handles Neovim, Node, Go and the other versions pinned in
  `mise/config.toml` (installed in step 4).
- **devenv-android** handles the Android SDK (see [below](#android-sdk)).
- **uv** handles Python:

  ```sh
  curl -LsSf https://astral.sh/uv/install.sh | sh
  ```

- **rustup** handles Rust:

  ```sh
  curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh
  source ~/.cargo/env
  rustup component add rust-analyzer
  ```

### Android SDK

For mobile apps (React Native / Expo). `devenv-setup` runs
`devenv-android` on every machine; it installs what's missing (about 3 GB):

- `platform-tools` (`adb`), the platform, the build tools, the NDK and
  CMake, in the versions React Native 0.88 asks for. The list is at the top
  of `bin/devenv-android`; when a project needs other versions, add them
  there.
- Into Android Studio's default folder: `~/Android/Sdk` on Debian,
  `~/Library/Android/sdk` on macOS. The zsh config exports it as
  `ANDROID_HOME` and puts `adb` on `PATH`.
- `sdkmanager` comes from Google's command-line tools (pinned and checked by
  SHA-256) on Debian, and from the Homebrew cask `android-commandlinetools`
  on macOS.
- The first time, it asks you to accept Google's SDK licence. If you
  decline, nothing is installed, and the setup goes on and lists
  `devenv-android` as a step left to do.
- On Debian, `android-udev-rules` lets `adb` reach a phone over USB without
  root.

No Android Studio and no emulator: apps run on a real phone. The JDK for the
builds isn't here either: each project pins its own in `mise.toml` (React
Native 0.88 needs `java = "temurin-17"`); `sdkmanager` runs on the global one.

## 4. Dotfiles

Clone the repo:

```sh
git clone git@github.com:lucattelli/the-2026-dev-env.git ~/the-2026-dev-env
```

Install mise:

```sh
curl https://mise.run | sh
```

Link the configs. Move any existing ones out of the way first.

```sh
mkdir -p ~/.config
ln -s ~/the-2026-dev-env/nvim ~/.config/nvim
ln -s ~/the-2026-dev-env/tmux ~/.config/tmux
ln -s ~/the-2026-dev-env/mise ~/.config/mise
ln -s ~/the-2026-dev-env/alacritty ~/.config/alacritty
```

zsh is the interactive shell (scripts stay in bash). Load the repo's zsh
config, clone Oh My Zsh for its git aliases (only the git plugin is loaded,
not Oh My Zsh itself), and make zsh the login shell (log out and back in
afterwards):

```sh
echo '[ -f ~/the-2026-dev-env/zsh/zshrc ] && . ~/the-2026-dev-env/zsh/zshrc' >> ~/.zshrc
git clone --depth 1 https://github.com/ohmyzsh/ohmyzsh ~/.local/share/ohmyzsh
sudo chsh -s /usr/bin/zsh "$USER"
```

The config sets `EDITOR` to Neovim, keeps 100k lines of history shared
between terminals, sets up completion with an arrow-key menu, loads the
git aliases (`gst`, `gco`, `gp`, `gl`...), suggestions as you type (right
arrow accepts) and syntax highlighting. It puts `~/.local/bin`,
`~/.cargo/bin` (zsh doesn't read `~/.profile`, where those are usually
added) and the repo's `bin/` (and opencode, if installed) on `PATH`,
activates mise, starts
the starship prompt and zoxide, aliases `fd` and `bat`
to their Debian names (`fdfind`, `batcat`) and adds the power profile
aliases from step 7. It also loads the fzf key bindings, using `fd` as the
file source so they respect `.gitignore`:

- `Ctrl+R`: fuzzy search through shell history
- `Ctrl+T`: insert a file path into the current command
- `Alt+C`: `cd` into a directory

Typing `fzf` on its own just opens the finder; the key bindings are what the
config adds. Every part is guarded, so the same file works on machines
where a tool is missing, and on macOS.

Open a new shell and install the pinned tools:

```sh
mise install
```

This also installs `gh`, `delta` and `lazygit`. Log in to the GitHub CLI
(GitHub.com, SSH, skip the key upload since it is already registered, log in
with a browser):

```sh
gh auth login
```

Use delta as git's pager:

```sh
git config --global core.pager delta
git config --global interactive.diffFilter "delta --color-only"
git config --global delta.navigate true
git config --global merge.conflictStyle zdiff3
```

`lazygit` needs no setup. It is the review step for agent work: stage hunk by
hunk (`enter`), commit (`c`, signed like any other commit), push (`P`).

Open `nvim` once. It installs the plugins and the language servers
(clangd, lua_ls, gopls). Restart it when done. Mason needs Go to build
gopls, which is why `mise install` comes first.

If tmux is already running, restart the server so every option applies:

```sh
tmux kill-server
```

### Shell tools

Also installed by `mise install`:

- **starship**: one-line prompt with directory, git branch and status, the
  project's language versions and the duration of slow commands. The config
  in `starship/` uses plain-text symbols, so no Nerd Font is needed.
- **zoxide**: `z <part of a path>` jumps to frequently used directories;
  `zi` picks one with fzf.
- **tealdeer**: `tldr <command>` shows practical examples. Download the
  pages once with `tldr --update`.
- **hyperfine**: `hyperfine 'cmd a' 'cmd b'` benchmarks commands.
- **lazydocker**: terminal dashboard for containers, logs and resources.
- **dust**: disk usage as a tree sorted by size, e.g. `dust -d 2 ~` or
  `sudo dust /var/lib/docker` to see what models and images take up.
- **Java (OpenJDK)** and **Quint**: Quint is a specification language
  in the TLA+ family (`quint run`, `quint verify`), used by the brl software
  factory; Java is there for its model checker.
- **glow**: renders Markdown in the terminal; `glow -p README.md` pages
  long files.

### Terminal

Install Alacritty and the font used by its config:

```sh
sudo apt install alacritty fonts-jetbrains-mono
```

Make it the default terminal:

```sh
sudo update-alternatives --config x-terminal-emulator
```

On LXQt, also set it in LXQt Configuration Center → Session Settings →
Basic Settings → Terminal emulator, which is what the menu and the keyboard
shortcut use.

The config reloads on save. To always start inside tmux, uncomment the
`[terminal.shell]` block in `alacritty/alacritty.toml`.

### Claude Code

Install with the native installer (no root, updates itself in the
background) and log in on first run. The free Claude.ai plan does not
include Claude Code.

```sh
curl -fsSL https://claude.ai/install.sh | bash
claude
```

Link the global `CLAUDE.md`, which tells Claude Code how this machine works
(mise, uv, Debian package names). Link the file, not the folder:
`~/.claude` also holds credentials and history that must stay out of git.

```sh
mkdir -p ~/.claude
ln -s ~/the-2026-dev-env/claude/CLAUDE.md ~/.claude/CLAUDE.md
```

Status line (model, directory and git branch with lines +/-, context bar,
weekly limit with reset time, session cost and duration). `devenv-setup`
links the script and sets only the `statusLine` key in
`~/.claude/settings.json`; the rest of that file stays per machine:

```sh
ln -s ~/the-2026-dev-env/claude/statusline.sh ~/.claude/statusline.sh
jq --arg cmd "bash $HOME/.claude/statusline.sh" \
  '.statusLine = {type: "command", command: $cmd}' ~/.claude/settings.json \
  > /tmp/cs.json && mv /tmp/cs.json ~/.claude/settings.json
```

Check with `/memory` inside a session. Claude Code runs commands in a
non-interactive shell that doesn't load the full shell config, so the zsh config's
aliases are not available there; `CLAUDE.md` covers that.

Workflow: run `claude` in a tmux pane next to Neovim (`prefix |` opens it in
the same directory). Edits show up in Neovim through `autoread` and tmux's
`focus-events`.

### Claude Code sandbox

`claude-sandbox` runs Claude Code without permission prompts inside a
container that only sees the current directory. Requires Docker (step 5).

```sh
cd ~/code/my-project
claude-sandbox            # extra args go to claude, e.g. --resume
```

- Mounted: the current directory at `/workspace` and `CLAUDE.md`
  (read-only). Not mounted: SSH keys, `~/.gitconfig`, the Docker socket,
  the rest of `$HOME`.
- Files are created with your UID/GID, so they belong to your user.
- mise and uv are in the image; projects with a `mise.toml` get the same
  tool versions with `mise install`.
- Login lives in the `claude-sandbox-config` volume, separate from
  `~/.claude`. On first run, open the printed URL on the host and paste the
  code back.
- The agent can't push and its commits would be unsigned. Review with
  `git diff` and commit from the host.
- Network access is unrestricted. Add an egress firewall before running it
  on sensitive code.

The image is built on first use and cached. To update Claude Code inside it:

```sh
docker build --no-cache -t claude-sandbox ~/the-2026-dev-env/claude/sandbox
```

### Other coding agents

Optional, for comparing models from other providers in the same workflow.

**Codex CLI** (OpenAI) is pinned in `mise/config.toml`, so `mise install`
already installed it. Run `codex` and choose *Sign in with ChatGPT*; usage
comes from the ChatGPT plan (rolling 5-hour limits) or from an API key.
Codex reads `AGENTS.md`, so reuse the same instructions as Claude Code:

```sh
mkdir -p ~/.codex
ln -s ~/the-2026-dev-env/claude/CLAUDE.md ~/.codex/AGENTS.md
```

**opencode** works with many providers, including OpenCode Zen, its own
gateway with some free models:

```sh
curl -fsSL https://opencode.ai/install | bash
opencode
```

Inside it, run `/connect` → OpenCode Zen, then `/models` to pick a model.
Notes on Zen:

- Free models rotate and are usually limited-time.
- Some free models may use your prompts and code for training (e.g. Big
  Pickle). Check the privacy section of the Zen docs and prefer zero-retention
  ones. Never use free models on work or confidential code.
- With billing details on file, Zen auto-reloads credit when the balance gets
  low. Disable auto-reload or set a monthly limit.

Credentials for both live outside the repo (`~/.codex/`,
`~/.local/share/opencode/`).

### Wi-Fi and the shared printer (`mba`)

The mba runs 24/7 with the lid closed, so its profile pins it to one network
and makes it the home print server:

- `WIFI_SSID`: the NetworkManager connection for that network is
  system-wide (it connects at boot, before anyone logs in), preferred over
  any other network (`autoconnect-priority 100`) and has Wi-Fi power saving
  off, which keeps the Broadcom link from dropping. The password never goes
  in the repo: the first `devenv-setup` asks for it, and NetworkManager keeps
  it on the machine.
- `PRINTER_MATCH` / `PRINTER_QUEUE`: the HP Laser 107w, plugged into the
  mba's USB port, works driverless (AirPrint / IPP Everywhere): `ipp-usb`
  makes it look like a network printer ("HP Laser 103 107 108 (USB)"), and
  CUPS builds the queue from what it reports (`lpadmin -m everywhere`, URI
  found with `driverless`).
  The queue is shared and CUPS accepts jobs from the local network
  (`cupsctl --share-printers --remote-any`), advertised over Bonjour (Avahi).

The mba's Bonjour announcements don't reach the network (most likely its
Broadcom Wi-Fi driver drops outgoing multicast), so other machines don't
find `mba.local` or the printer on their own. They add it by the mba's IP
instead, which the router reserves for it (DHCP reservation by MAC address,
`192.168.15.8`). That address lives in `lan.sh`, the settings every machine
shares.

Printing from other machines on the same network:

- Linux and macOS (every profile here): `devenv-setup` adds the queue
  `HP_Laser_107w` from `ipp://192.168.15.8:631/printers/HP_Laser_107w`
  (driverless: `lpadmin -m everywhere` on Linux; on the Mac, where that
  fails, the PPD comes from Apple's `ipp2ppd`). CUPS asks the
  mba what the printer can do, so it only works at home with the mba on;
  elsewhere the step waits for the next run, and `devenv-check` lists it as
  a todo. On Linux it also becomes the default printer if there's none. A
  profile can skip it with `LAN_PRINTER_URI=""`.
- macOS by hand: System Settings > Printers & Scanners > Add Printer… > IP
  tab: address `192.168.15.8`, protocol IPP, queue `printers/HP_Laser_107w`,
  use AirPrint.
- Windows 10/11: Settings > Bluetooth & devices > Printers & scanners >
  Add device > "Add manually" > "Select a shared printer by name":
  `http://192.168.15.8:631/printers/HP_Laser_107w` (Windows picks the
  Microsoft IPP Class Driver; no HP driver).

Since the printer is on the mba's USB port, printing goes through the mba:
it has to be on (it runs 24/7). If the mba's IP ever changes, change it in
the router's reservation and in `lan.sh`.

### Hermes Agent (`mba`)

[Hermes Agent](https://github.com/NousResearch/hermes-agent) runs on the
`mba` as an always-on assistant reached over Telegram (`HERMES=yes`, with
`ALWAYS_ON=yes` so it keeps running with the lid closed). `devenv-setup`:

- creates a `hermes` user without sudo and with a private home, so an agent
  that takes commands from a chat can't see your home, SSH keys or `gh`
  login;
- enables linger for it, so its gateway (a systemd user service) starts at
  boot without a login;
- runs the official installer as `hermes`, without computer use (no screen
  with the lid closed). Everything lands in `~hermes/.hermes`, with its own
  uv, Python and Node, outside mise;
- installs Hermes's own Chromium (`hermes pm install chromium`) for its
  browser tools.

The rest is interactive, once:

```sh
sudo -iu hermes
hermes setup            # Nous Portal (sign in; ChatGPT plan sharing), a model; decline shared metrics
hermes setup gateway    # Telegram: bot token from @BotFather, only your user ID (@userinfobot)
hermes gateway start
```

#### Google

Not through the agent's browser. Google refuses sign-ins typed by an
automated browser ("This browser or app may not be secure"), even with the
password in Hermes's vault. Signing in by hand in a persistent browser
profile (`browser.user_data_dir`) was tried too: the cookies were saved,
but Hermes recreated the profile directory when its next browser session
started, so the agent was signed out again. Use Hermes's Google Workspace
skill instead: OAuth, approved in your own browser, limited to the scopes
you choose and revocable in the Google account.

#### Newsletter digest

`hermes/scripts/` holds scripts for its cron jobs; `devenv-setup` copies
them to `~hermes/.hermes/scripts/` (re-run it after changing them).

Each newsletter has its own pre-run script (`newsletter-<name>.py`, a few
lines that call `newsletters.py`) and its own cron job, so each arrives as
its own Telegram message. The script lists the newsletter's issues (for
now Beehiiv sites, whose `/archive` lists them) and, if the latest one is
new, passes its text to the agent; otherwise the agent isn't woken. No LLM,
no secrets. State: `~hermes/.hermes/newsletters/<name>.json` (delete it to
get the latest issue again).

Newsletter text is written by third parties and may carry prompt
injection, so cron jobs run without tools (`platform_toolsets.cron: []`;
an empty list means no toolsets at all, and a job that needs tools opts in
with its own `enabled_toolsets`).

#### Quote alerts

`finance_watch.py` checks USD/BRL, GBP/BRL and Uber (NYSE) against the
previous daily close on Yahoo Finance, every 15 minutes on weekdays, and
prints an alert when one moved past its threshold (1% for the currencies,
3% for Uber), once per direction per day. It runs as a `--no-agent` job:
no LLM, its output is the Telegram message, and no output means no
message. State: `~hermes/.hermes/finance-watch/market-alerts.json`. Test
with `python3 finance_watch.py --check` as `hermes` (shows the quotes,
changes nothing). To watch another asset or change a threshold, edit
`ASSETS` and re-run `devenv-setup`.

#### Cron jobs

Once the Telegram gateway is set up, `devenv-setup` sets the cron toolsets
and creates the jobs, each only if no job runs its script yet (so existing
jobs and their history stay):

| Job | Schedule (São Paulo) | Script | Mode |
| --- | --- | --- | --- |
| `the-code` | 08:00 daily | `newsletter-the-code.py` | agent summary |
| `the-code-cybersecurity` | 08:00 daily | `newsletter-the-code-cybersecurity.py` | agent summary |
| Alertas de cotação | every 15 min, Mon–Fri | `finance_watch.py` | `--no-agent` |

They deliver to the first user in the gateway's `TELEGRAM_ALLOWED_USERS`,
read on the machine, so the Telegram ID stays out of this repo. The
newsletter prompt is in `devenv-setup`. Test with `hermes cron run <name>`;
`hermes cron list` shows the jobs; `hermes cron edit <job id> --prompt
"..."` changes one (a job that already exists isn't touched by the setup).
To add a newsletter, copy a `newsletter-*.py` script with its name and URL,
add its `cron_job` line in `devenv-setup` and re-run it.

Update it with `sudo -iu hermes`, then `hermes update` (`devenv-update`
doesn't). Logs: `journalctl --user -u hermes-gateway` as `hermes`. Bot
token and sessions live in `~hermes/.hermes`, outside the repo. The Wi-Fi
connection must be available to all users (the default) so the gateway has
network before anyone logs in.

## 5. Docker

Install from Docker's official repository, not the `docker.io` package:

```sh
sudo apt install ca-certificates curl
sudo install -m 0755 -d /etc/apt/keyrings
sudo curl -fsSL https://download.docker.com/linux/debian/gpg -o /etc/apt/keyrings/docker.asc
sudo chmod a+r /etc/apt/keyrings/docker.asc

sudo tee /etc/apt/sources.list.d/docker.sources <<EOT
Types: deb
URIs: https://download.docker.com/linux/debian
Suites: trixie
Components: stable
Signed-By: /etc/apt/keyrings/docker.asc
EOT

sudo apt update
sudo apt install docker-ce docker-ce-cli containerd.io \
  docker-buildx-plugin docker-compose-plugin
sudo usermod -aG docker $USER
```

Log out and back in, then check:

```sh
docker run hello-world
```

Note: membership in the `docker` group is equivalent to root access.

## 6. System snapshots

On ext4, Timeshift works in rsync mode: it copies the system (not `/home`)
and each new snapshot only stores the files that changed.

`devenv-setup` owns the whole config (changes made in the GUI are reset on
the next run) and takes the first snapshot if there is none yet:

- **Type:** rsync.
- **Location:** the system partition. That protects against a bad update,
  but not against a dead drive. A machine with a second disk sets
  `TIMESHIFT_LABEL` in its profile (Inspiron: `snapshots`); the setup then
  uses the partition with that label, and until it exists lists the
  `mkfs.ext4 -L` command to create it.
- **Schedule:** daily (keep 5) and weekly (keep 2), no boot snapshots.
  Timeshift itself adds the hourly check to `/etc/cron.d/timeshift-hourly`.
- **Users:** `/home` and `/root` excluded. Code lives in git, config in this
  repo.

Check it:

```sh
sudo timeshift --list
```

Take a manual snapshot before risky changes (drivers, backports packages,
partitioning):

```sh
sudo timeshift --create --comments "before <change>"
```

To roll back, use the GUI or `sudo timeshift --restore`. If the system no
longer boots, start a live USB, install Timeshift there and restore from
the snapshot partition.

## 7. Hardware-specific (laptops)

### NVIDIA GPU

For Turing and newer cards supported by the driver in the Debian repos.
Check Secure Boot first:

```sh
mokutil --sb-state
```

Install the driver:

```sh
sudo apt install linux-headers-amd64 nvidia-driver firmware-misc-nonfree
```

If Secure Boot is enabled, enroll the DKMS key before rebooting, then choose
"Enroll MOK" on the next boot:

```sh
sudo mokutil --import /var/lib/dkms/mok.pub
```

A warning about the `nouveau` module being loaded is expected. Reboot and
check:

```sh
nvidia-smi
```

Very recent GPUs (e.g. RTX 50 series) may need a newer driver from
backports or NVIDIA's own repository.

### GPU in containers

Requires the NVIDIA driver above and Docker from step 5. Add NVIDIA's
repository:

```sh
sudo curl -fsSL https://nvidia.github.io/libnvidia-container/gpgkey \
  -o /etc/apt/keyrings/nvidia-container-toolkit.asc

sudo tee /etc/apt/sources.list.d/nvidia-container-toolkit.sources <<EOT
Types: deb
URIs: https://nvidia.github.io/libnvidia-container/stable/deb/amd64
Suites: /
Signed-By: /etc/apt/keyrings/nvidia-container-toolkit.asc
EOT
```

Install the toolkit and register it with Docker:

```sh
sudo apt update
sudo apt install nvidia-container-toolkit
sudo nvidia-ctk runtime configure --runtime=docker
sudo systemctl restart docker
```

Check that a container sees the GPU (the process list is empty inside a
container, which is expected):

```sh
docker run --rm --gpus all debian:trixie nvidia-smi
```

Example: run ollama with GPU acceleration. The `ollama` volume keeps the
downloaded models when the container is removed.

```sh
docker run -d --gpus all --name ollama \
  -v ollama:/root/.ollama -p 11434:11434 ollama/ollama
docker exec -it ollama ollama run qwen2.5-coder:7b
```

To start ollama with the system: `docker update --restart unless-stopped ollama`.

To ask the local model from the shell, install `llm` with the ollama plugin
(`llm install` doesn't work inside uv environments, hence `--with`):

```sh
uv tool install llm --with llm-ollama
llm models default ollama/qwen2.5-coder:7b
llm "how do I list open ports on linux?"
cat error.log | llm "explain this error"
```

The plugin asks ollama for its models at runtime, so ollama must be running;
otherwise `llm` reports an unknown model. Since llm-ollama 0.20 the models
are named with an `ollama/` prefix (`llm models list` shows them).

### Local code completion (llama.vim)

The Neovim config includes llama.vim, which shows inline completions from a
local model served by llama.cpp. It is off when Neovim starts; run
`:LlamaEnable` to turn it on. Machines without the server are unaffected.

Run the server in a container:

```sh
docker run -d --gpus all --name llama-fim --restart unless-stopped \
  -p 127.0.0.1:8012:8012 -v llama-cache:/root/.cache \
  ghcr.io/ggml-org/llama.cpp:server-cuda \
  --fim-qwen-1.5b-default --host 0.0.0.0
```

The preset downloads Qwen 2.5 Coder 1.5B, listens on port 8012 (the plugin's
default endpoint) and loads the whole model on the GPU. The port is bound to
localhost only, and the volume keeps the downloaded model.

Once enabled, `Tab` accepts a suggestion and `Ctrl+F` toggles it manually;
see `:help llama`.

VRAM: on a 6 GB card the completion model (~2 GB) and a 7B ollama model
(~5 GB) don't fit together. ollama frees its VRAM after a few idle minutes;
stop the completion server (`docker stop llama-fim`) before heavy ollama use.

### Keyboard (Vial)

Vial configures keyboards running Vial firmware (e.g. a Corne). Allow your
user to access them; the rule only matches Vial devices:

```sh
export USER_GID=$(id -g)
sudo --preserve-env=USER_GID sh -c 'echo "KERNEL==\"hidraw*\", SUBSYSTEM==\"hidraw\", ATTRS{serial}==\"*vial:f64c2b3c*\", MODE=\"0660\", GROUP=\"$USER_GID\", TAG+=\"uaccess\", TAG+=\"udev-acl\"" > /etc/udev/rules.d/99-vial.rules && udevadm control --reload && udevadm trigger'
```

Reconnect the keyboard. The AppImage needs FUSE 2. Download it from
get.vial.today and put it on `PATH`:

```sh
sudo apt install libfuse2t64
mv ~/Downloads/Vial-*.AppImage ~/.local/bin/vial
chmod +x ~/.local/bin/vial
```

The web version (vial.rocks) needs the same udev rule and a Chromium-based
browser (WebHID), such as the Chromium from step 8; Firefox doesn't
support it.

### Bluetooth

```sh
sudo apt install rfkill blueman
sudo rfkill unblock bluetooth
```

### Power profiles

```sh
sudo apt install power-profiles-daemon
powerprofilesctl list
```

The zsh config adds the `perf`, `bal` and `eco` aliases.

### Hibernation

Hibernation writes RAM to swap and powers off completely: no battery drain,
but a slower resume than sleep. Take a Timeshift snapshot first. The worst
case is losing the open session, not the system.

Requirements:

- A swap partition at least as large as RAM (`free -h`, `lsblk -f`).
- Secure Boot disabled. With Secure Boot on, kernel lockdown blocks
  hibernation.

Check that the initramfs knows where to resume from. The UUID must match the
swap partition in `lsblk -f`:

```sh
cat /etc/initramfs-tools/conf.d/resume
```

If the file is missing, create it with `RESUME=UUID=<swap-uuid>`.

With the NVIDIA driver, video memory must be saved too, or the screen comes
back black. Debian 13 mounts `/tmp` in RAM, so point the driver to a
directory on disk:

```sh
echo "options nvidia NVreg_PreserveVideoMemoryAllocations=1 NVreg_TemporaryFilePath=/var/tmp" \
  | sudo tee /etc/modprobe.d/nvidia-power.conf
sudo update-initramfs -u
```

The `nvidia-hibernate` and `nvidia-resume` services ship with the driver and
must be enabled (`systemctl list-unit-files | grep nvidia`).

Reboot and check that the options are active (`1` and `"/var/tmp"`):

```sh
grep -E "PreserveVideoMemory|TemporaryFilePath" /proc/driver/nvidia/params
```

Save your work and test:

```sh
systemctl hibernate
```

If the session doesn't come back, reboot and look at the previous attempt:

```sh
journalctl -b -1 | grep -iE "PM:|hibernat|nvidia" | tail -40
```

### Lid and sleep

Closing the lid suspends; hibernation is used on demand, with
`systemctl hibernate` or from the LXQt leave menu. Suspend wakes up as soon
as the lid opens, while hibernation needs the power button (unless the BIOS
has a "Flip to Start" option). The NVIDIA video memory option above also
makes suspend more reliable.

The lid is handled by LXQt: LXQt Configuration Center → Power Management →
Lid, with the lid watcher enabled and the action set to *Suspend*. Check
that LXQt holds the lid lock:

```sh
systemd-inhibit --list | grep -i lid
```

To let systemd-logind handle the lid instead (e.g. to hibernate on close),
disable the LXQt lid watcher and add a drop-in in
`/etc/systemd/logind.conf.d/`. Reload it with
`sudo systemctl kill -s HUP systemd-logind`, never with a restart, which
ends the graphical session.

Machines with `ALWAYS_ON=yes` in their profile (`mba`) keep running with
the lid closed while on AC power, to serve as an always-on host.
`devenv-setup` adds `/etc/systemd/logind.conf.d/lid.conf`
(`HandleLidSwitchExternalPower=ignore`, which covers the time before login)
and enables linger, so user services start at boot without a login. In the
LXQt session, set Power Management → Lid → action on AC power to *Nothing*
(and keep *Suspend* on battery), and make sure idle suspend is off on AC.
On battery the lid still suspends.

## 8. Everyday apps

LibreOffice, Thunderbird (ESR) and Chromium come from the Debian repos and
get security updates with the system. The `l10n` packages are the Portuguese
interfaces; `hunspell-pt-br` is the spell checker. Chromium is also the
browser for WebHID tools such as vial.rocks.

```sh
sudo apt install libreoffice libreoffice-l10n-pt-br hunspell-pt-br \
  thunderbird thunderbird-l10n-pt-br firefox-esr firefox-esr-l10n-pt-br \
  chromium chromium-l10n
```

Firefox is the default browser (`xdg-settings` for links opened by apps,
`x-www-browser` for the rest); Chromium stays installed as a second one.
PDFs open in qpdfview, LXQt's own viewer (`xdg-mime default
qpdfview.desktop application/pdf`, per user in `~/.config/mimeapps.list`):
LibreOffice Draw registers for PDFs too and can otherwise win the default.

Bitwarden isn't in the Debian repos; install it from Flathub. Set up
Flatpak once, then log out and back in so its apps show up in the menu:

```sh
sudo apt install flatpak
flatpak remote-add --if-not-exists flathub https://dl.flathub.org/repo/flathub.flatpakrepo
flatpak install flathub com.bitwarden.desktop
```

Dropbox also comes from Flathub (`com.dropbox.Client`); `devenv-setup`
installs it on every machine unless the profile sets `DROPBOX=no` (the
`mba`, for its small disk). Turned off on a machine that had it, setup
uninstalls it and lists `~/Dropbox` and its data folders with their size,
for you to delete once checked (it never deletes them). Open it
from the menu once to sign in; it syncs into `~/Dropbox`. The setup also
starts it at every login, with `~/.config/autostart/com.dropbox.Client.desktop`,
because the Flatpak leaves no autostart entry of its own.
`X-LXQt-Need-Tray=true` makes LXQt wait for the panel's tray first.

Also install the Bitwarden browser extension for filling in passwords.
Optionally, the CLI (`bw`) reads secrets from the shell, e.g.
`export API_KEY=$(bw get password my-api)`:

```sh
mise use -g npm:@bitwarden/cli
```

## Maintenance

### Weekly: `devenv-update`

`bin/devenv-update` updates everything that can be updated from the shell,
in order, and stops at the first error:

0. This repo: `git fetch`, and if there are new commits, a fast-forward
   pull and a restart of `devenv-update` with the new version (if the pull
   can't fast-forward because of local changes, it says so and goes on
   with the current version).
1. Timeshift snapshot (macOS: Time Machine local snapshot)
2. APT (Debian plus the Docker and NVIDIA repos), then `autoremove` for
   old kernels and leftover dependencies
   (macOS: Homebrew `update`, `upgrade`, `cleanup`)
3. Flatpak
4. mise itself and its tools, within their pinned ranges
5. Android SDK packages, within their pinned versions (`platform-tools`
   follows the latest)
6. uv itself and uv tools (`llm`)
7. Claude Code plugins from the `brl` marketplace (they also auto-update
   in the background during sessions)
8. zsh git aliases (`git pull` of the Oh My Zsh clone)
9. Rust (`rustup update`)
10. tldr pages
11. `devenv-setup`, when step 0 brought new commits, so new packages,
    configs and host profile changes are applied in the same run.
    `devenv-update --setup` runs it even without new commits;
    `devenv-update --no-setup` skips it.
12. `devenv-check`, showing only what isn't ok (FAIL and todo lines, by
    section, plus the count). It doesn't fail the update.

It asks for the sudo password once, keeps the APT and Flatpak
confirmations so you can review what changes, and skips tools that aren't
installed, so it also runs on other machines.

Manual snapshots are not pruned by Timeshift's schedule. Every few weeks,
list them with `sudo timeshift --list` and remove old ones with
`sudo timeshift --delete`.

### Occasionally, by hand

- Neovim plugins: `:lua vim.pack.update()`
- Language servers: `:Mason`, then `U`
- Container images: `docker pull ollama/ollama` and
  `docker pull ghcr.io/ggml-org/llama.cpp:server-cuda`, then recreate the
  `ollama` and `llama-fim` containers with their `docker run` commands
  (models live in volumes and are kept)
- Claude sandbox image:
  `docker build --no-cache -t claude-sandbox ~/the-2026-dev-env/claude/sandbox`
- Firmware: `fwupdmgr refresh && fwupdmgr update`
- Vial: download the new AppImage when there is a release

Claude Code updates itself in the background; opencode has its own update
command (`opencode --help`).

### Reloading configs

- Neovim: `<leader>o`
- tmux: `prefix R`
