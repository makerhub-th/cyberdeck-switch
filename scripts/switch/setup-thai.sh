#!/bin/bash
# Thai input (fcitx5 + libthai) and Thai fonts. Usage: sudo bash setup-thai.sh   then reboot. Toggle: Ctrl+Space
set -e
U=${SUDO_USER:?run with sudo from your own user}; H=$(getent passwd "$U" | cut -d: -f6); G=$(id -gn "$U")
apt-get update
apt-get install -y fcitx5 fcitx5-libthai fcitx5-config-qt kde-config-fcitx5 fonts-thai-tlwg fonts-noto-core language-pack-th
sudo -u "$U" im-config -n fcitx5 || true
pkill -u "$U" -x fcitx5 || true; sleep 1   # fcitx5 rewrites the profile when it exits
install -d -o "$U" -g "$G" "$H/.config/fcitx5"
[ -f "$H/.config/fcitx5/profile" ] && cp -p "$H/.config/fcitx5/profile" "$H/.config/fcitx5/profile.bak"
cat > "$H/.config/fcitx5/profile" <<P
[Groups/0]
Name=Default
Default Layout=us
DefaultIM=libthai

[Groups/0/Items/0]
Name=keyboard-us
Layout=

[Groups/0/Items/1]
Name=libthai
Layout=

[GroupOrder]
0=Default
P
chown "$U:$G" "$H/.config/fcitx5/profile"
echo "เสร็จ รีบูตหนึ่งครั้ง แล้วสลับภาษาด้วย Ctrl+Space"
