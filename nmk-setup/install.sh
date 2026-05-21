#!/bin/bash
# NMK-Ai AGNOS Customization Installer
# القائد الآلي — الجيل الثالث
# Run on a fresh AGNOS device: sudo bash install.sh

set -e

if [ "$EUID" -ne 0 ]; then
    echo "❌ Run with: sudo $0"
    exit 1
fi

SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"

echo "════════════════════════════════════════════════════════"
echo "  NMK-Ai AGNOS Customization Installer"
echo "  القائد الآلي — الجيل الثالث"
echo "════════════════════════════════════════════════════════"

# 1. Remount system partition as rw
echo "[1/7] Remounting / as read-write..."
mount -o remount,rw /

# 2. Install NMK motd
echo "[2/7] Installing NMK welcome screen..."
cp "$SCRIPT_DIR/files/motd/00-comma" /etc/update-motd.d/00-comma
cp "$SCRIPT_DIR/files/motd/10-header" /etc/update-motd.d/10-header
chmod +x /etc/update-motd.d/00-comma /etc/update-motd.d/10-header

# 3. Update flash.comma.ai -> flash.nmk.ai
echo "[3/7] Updating flash URL..."
sed -i 's|flash\.comma\.ai|flash.nmk.ai|g' /etc/update-motd.d/* 2>/dev/null || true

# 4. Set hostname (comma-XXXX -> nmk-XXXX)
echo "[4/7] Setting hostname..."
CURRENT=$(hostname)
NEW="${CURRENT/comma-/nmk-}"
if [ "$CURRENT" != "$NEW" ]; then
    hostnamectl set-hostname "$NEW"
    sed -i "s/$CURRENT/$NEW/g" /etc/hosts
    echo "    $CURRENT -> $NEW"
else
    echo "    Already: $CURRENT"
fi

# 5. Create nmk user (shares UID 1000 with comma, same /home/comma)
echo "[5/7] Creating nmk user..."
if ! grep -q "^nmk:" /etc/passwd; then
    echo "nmk:x:1000:1000::/home/comma:/bin/bash" >> /etc/passwd
    grep "^comma:" /etc/shadow | sed 's/^comma:/nmk:/' >> /etc/shadow
    echo "    ✓ User nmk created"
else
    echo "    ✓ User nmk already exists"
fi

# 6. Configure SSH (allow login with /tmp/authorized_keys)
echo "[6/7] Configuring SSH..."
if ! grep -q "AuthorizedKeysFile.*tmp/authorized_keys" /etc/ssh/sshd_config; then
    sed -i 's|^#*AuthorizedKeysFile.*|AuthorizedKeysFile /data/params/d/GithubSshKeys /tmp/authorized_keys|' /etc/ssh/sshd_config
    systemctl restart ssh 2>/dev/null || true
    echo "    ✓ sshd_config updated"
else
    echo "    ✓ sshd_config already configured"
fi

# 7. Set up PS1 prompt (use $LOGNAME so nmk shows as 'nmk' not 'comma')
echo "[7/7] Setting up colored prompt..."
if ! grep -q "NMK: Final PS1" /home/comma/.bashrc; then
    cat "$SCRIPT_DIR/files/bashrc-append.txt" >> /home/comma/.bashrc
    echo "    ✓ PS1 added to ~/.bashrc"
else
    echo "    ✓ PS1 already configured"
fi

# Regenerate dynamic motd
run-parts /etc/update-motd.d/ > /run/motd.dynamic 2>/dev/null || true

echo ""
echo "════════════════════════════════════════════════════════"
echo "  ✅ Installation complete!"
echo "════════════════════════════════════════════════════════"
echo "  Hostname:  $(hostname)"
echo "  Users:     comma, nmk (shared /home/comma, UID 1000)"
echo "  SSH:       ssh nmk@$(hostname).local  (or nmk@<ip>)"
echo "  Next:      Logout & login to see new prompt"
echo "════════════════════════════════════════════════════════"
