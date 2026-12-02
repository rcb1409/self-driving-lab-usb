#!/bin/bash
# Double-click to open the notebook on a Mac. (On Linux: bash start_mac.command)
# The first start installs uv (a small Python tool) and the packages: a few minutes.
cd "$(dirname "$0")" || exit 1
export PATH="$HOME/.local/bin:/opt/homebrew/bin:/usr/local/bin:$PATH"
if ! command -v uv >/dev/null 2>&1; then
  echo "Installing uv (one time)..."
  curl -LsSf https://astral.sh/uv/install.sh | sh || exit 1
fi
echo "Starting JupyterLab. Your browser will open the notebook."
echo "Keep this window open while you work. Close it to stop."
uv run --no-project --python ">=3.10" --with-requirements requirements.txt \
  jupyter lab self_driving_lab.ipynb
