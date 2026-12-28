# Lenovo Legion 5 15IMH05H: i7-10750H, 64 GB, RTX 2060 (Turing).
# BIOS in Discrete Graphics mode, so the NVIDIA GPU drives every display.
KERNEL=stable          # stable | backports
# NVIDIA's repo driver (590+, open modules, which Turing supports), not
# Debian's 550: current llama.cpp CUDA images (server-cuda, server-cuda12)
# need a newer CUDA than 550's 12.4 ("forward compatibility was attempted on
# non supported HW") and fell back to the CPU.
GPU=nvidia-repo        # none | nvidia-debian | nvidia-repo
HYBRID_GPU=no          # yes: Intel + NVIDIA, use prime-run for the NVIDIA GPU
# This machine is a server whose own work needs the GPU's 6 GB, so no ollama
# or llama.cpp containers.
LOCAL_AI=no
GPU_CONTAINERS=yes     # NVIDIA's container toolkit; without this line, as LOCAL_AI
DOCKER_ON_DEMAND=no    # yes: Docker starts on first use instead of at boot
ZRAM=no                # yes: compressed swap in RAM, for low-memory machines
ALWAYS_ON=yes          # keeps running with the lid closed, on AC power
# A home server, on AC power all the time, lid open for air: the battery
# stops charging at ~60%, the screen turns off after 10 minutes idle (and
# the animation never shows), Wi-Fi as on the mba (cable later), and only
# SSH and mDNS come in from the home network.
BATTERY_CONSERVATION=yes
SCREENSAVER=10
SCREEN_OFF=10
WIFI_SSID="Burgundy-Vivo"
FIREWALL=lan
BLUETOOTH=off
NVIDIA_PERSISTENCE=yes # GPU containers start without waiting for the driver
EXTRA_PACKAGES="ffmpeg restic nvidia-modprobe"
KERNEL_PARAMS=""        # extra kernel command line options, kept in GRUB
# Brazilian ABNT2 keyboard (ç key, AltGr).
KEYBOARD_MODEL=abnt2
KEYBOARD_LAYOUT=br
KEYBOARD_VARIANT=""
# A click with three fingers on the touchpad comes out as a middle click,
# which closes windows from the taskbar: middle acts as left.
MIDDLE_BUTTON=left
# Two SSDs: the system on the larger one, Timeshift snapshots on the other,
# formatted ext4 with this label (a second disk survives the system disk
# dying).
TIMESHIFT_LABEL=snapshots
