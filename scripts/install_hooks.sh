#!/bin/bash

# Installation script for pre-commit hook
# This copies the pre-commit hook template to .git/hooks/ and makes it executable

REPO_ROOT=$(git rev-parse --show-toplevel)
HOOK_SRC="$REPO_ROOT/scripts/hooks/pre-commit"
HOOK_DEST="$REPO_ROOT/.git/hooks/pre-commit"

echo "Installing pre-commit hook for ZMK keymap SVG generation..."

# Check if source hook exists
if [ ! -f "$HOOK_SRC" ]; then
    echo "Error: Hook template not found at $HOOK_SRC"
    exit 1
fi

# Create hooks directory if it doesn't exist
mkdir -p "$REPO_ROOT/.git/hooks"

# Check if hook already exists
if [ -f "$HOOK_DEST" ]; then
    echo "Warning: pre-commit hook already exists"
    read -p "Overwrite existing hook? (y/n) " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        echo "Installation cancelled"
        exit 0
    fi
fi

# Copy and make executable
cp "$HOOK_SRC" "$HOOK_DEST"
chmod +x "$HOOK_DEST"

echo "✓ Pre-commit hook installed successfully!"
echo ""
echo "The hook will automatically regenerate SVG diagrams when you commit"
echo "changes to config/sb_corne.keymap"
echo ""
echo "To manually regenerate SVGs, run:"
echo "  python3 scripts/generate_keymaps.py"
