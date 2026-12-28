# The home network, shared by every machine: devenv-setup and devenv-check
# read this before hosts/<host>.sh, so a profile can override any of it
# (LAN_PRINTER_URI="" skips the printer on that machine).
#
# The HP Laser 107w hangs off the mba's USB port and the mba shares it (see
# PRINTER_MATCH in hosts/mba.sh). Every other machine adds it by the mba's
# IP: its Bonjour announcements don't reach the network over its Broadcom
# Wi-Fi, so it doesn't show up on its own. The router reserves 192.168.15.8
# for the mba (DHCP reservation by MAC address).
LAN_SUBNET=192.168.15.0/24     # the router's network, for FIREWALL=lan
LAN_PRINTER_QUEUE=HP_Laser_107w
LAN_PRINTER_NAME="HP Laser 107w (mba)"
LAN_PRINTER_URI="ipp://192.168.15.8:631/printers/HP_Laser_107w"
