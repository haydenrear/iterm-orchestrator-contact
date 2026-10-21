#!/bin/sh
# Installs the orc-contact wrapper into $SKILL_MANAGER_BIN_DIR. The script itself stays in the
# skill (python3 stdlib only), so the wrapper must resolve the skill's root at run time.
set -eu
: "${SKILL_MANAGER_BIN_DIR:?}" "${SKILL_DIR:?}"
target="$SKILL_MANAGER_BIN_DIR/orc-contact"
cat > "$target" <<WRAP
#!/bin/sh
exec /usr/bin/env python3 -I "$SKILL_DIR/scripts/orc_contact.py" "\$@"
WRAP
chmod 0755 "$target"
echo "installed $target"
