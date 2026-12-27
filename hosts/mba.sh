# MacBook Air 11" (2014): Haswell, 4 GB, Intel HD graphics, Broadcom BCM4360
# Wi-Fi (needs broadcom-sta-dkms; the installer has no driver for it, so use
# Ethernet or USB tethering during install). Kept lean: no local AI, Docker
# only on demand, compressed swap in RAM.
KERNEL=stable          # newer kernels tend to break broadcom-sta
GPU=none
HYBRID_GPU=no
LOCAL_AI=no
DOCKER_ON_DEMAND=yes
# Small disk (and 4 GB of RAM): no Dropbox.
DROPBOX=no
ZRAM=yes
# Runs 24/7 plugged in with the lid closed (e.g. as an agent host): logind
# ignores the lid on AC power and user services start at boot (linger).
ALWAYS_ON=yes
# Often left open (for the occasional change, and it cools better): the
# screensaver animation starts after SCREENSAVER minutes idle, and the
# screen (backlight included) turns off after SCREEN_OFF.
SCREENSAVER=10
SCREEN_OFF=30
# Turning the screen off leaves its backlight lit (only acpi_video0 here):
# switch the backlight off with it.
BACKLIGHT_WITH_SCREEN=yes
# Hermes Agent (Nous Research) as an always-on assistant over Telegram, in
# its own user. Needs ALWAYS_ON.
HERMES=yes
EXTRA_PACKAGES="broadcom-sta-dkms"
# Without this the SSD isn't detected (also needed at the installer's boot
# menu: press e and add it after the "---").
KERNEL_PARAMS="intel_iommu=off"
# Always on this Wi-Fi network (the password is asked once and kept by
# NetworkManager on the machine, never here).
WIFI_SSID="Burgundy-Vivo"
# Home print server: the HP Laser 107w on the mba's USB port, shared on the
# network. Over USB (ipp-usb) it calls itself "HP Laser 103 107 108 (USB)".
PRINTER_MATCH="HP Laser 103 107 108"
PRINTER_QUEUE=HP_Laser_107w
