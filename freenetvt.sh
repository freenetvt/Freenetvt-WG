#!/usr/bin/env bash
set -e

REPO_DIR="$HOME/Freenetvt-WG"
REPO_URL="https://github.com/freenetvt/Freenetvt-WG.git"

echo "=== Freenetvt Quick Setup & Runner ==="

if [ ! -d "$REPO_DIR/.git" ]; then
  echo "Cloning repository..."
  git clone "$REPO_URL" "$REPO_DIR"
else
  echo "Updating repository..."
  git -C "$REPO_DIR" pull --ff-only
fi

cd "$REPO_DIR"
python run.py
