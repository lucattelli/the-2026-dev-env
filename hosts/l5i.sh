# Lenovo Legion 5 15IMH05H: i7-10750H, 64 GB, RTX 2060 (Turing).
# BIOS in Discrete Graphics mode, so the NVIDIA GPU drives every display.
KERNEL=stable          # stable | backports
GPU=nvidia-debian      # none | nvidia-debian | nvidia-repo
HYBRID_GPU=no          # yes: Intel + NVIDIA, use prime-run for the NVIDIA GPU
LOCAL_AI=yes           # ollama + llama.cpp containers on the GPU
DOCKER_ON_DEMAND=no    # yes: Docker starts on first use instead of at boot
ZRAM=no                # yes: compressed swap in RAM, for low-memory machines
EXTRA_PACKAGES=""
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
