#!/usr/bin/env bash
# Runs Finance Heartbeat on this Ubuntu (WSL) machine with a small free local model.
# Run once, yourself (it needs your sudo password):  bash ~/finance-heartbeat/setup-local.sh
set -e
cd ~/finance-heartbeat
MODEL="${OLLAMA_MODEL:-huihui_ai/qwen3-abliterated:4b}"   # ~2.5 GB, fits in 7 GB RAM

# 1. Python packages
sudo apt-get update -qq && sudo apt-get install -y -qq python3-venv curl git zstd
[ -x .venv/bin/pip ] || { rm -rf .venv; python3 -m venv .venv; }
.venv/bin/pip install -q -r requirements.txt

# 2. Ollama + the 4B abliterated model
command -v ollama >/dev/null || curl -fsSL https://ollama.com/install.sh | sh
sudo systemctl enable --now ollama 2>/dev/null || (ollama serve >/tmp/ollama.log 2>&1 &)
for i in $(seq 1 30); do curl -s localhost:11434/api/tags >/dev/null && break; sleep 1; done
ollama pull "$MODEL"

# 3. The script cron runs. It decides the run type in US Eastern time itself,
#    so it works whatever time zone this PC is set to.
cat > run-local.sh <<EOF
#!/usr/bin/env bash
cd ~/finance-heartbeat
export OLLAMA_MODEL="$MODEL" LLM_PROVIDER=ollama
H=\$(TZ=America/New_York date +%H); DOW=\$(TZ=America/New_York date +%u)
KIND="\${1:-}"
if [ -z "\$KIND" ]; then
  if [ "\$H" = "18" ]; then KIND=daily
  elif [ "\$DOW" -le 5 ] && [ "\$H" -ge 9 ] && [ "\$H" -le 16 ]; then KIND=hourly
  else exit 0; fi
fi
export HEARTBEAT_KIND="\$KIND"
echo "== \$(date) \$KIND =="
.venv/bin/python -m bot --no-notify
EOF
chmod +x run-local.sh

# 4. Check every hour at :40; run-local.sh skips hours outside the schedule
( crontab -l 2>/dev/null | grep -v run-local.sh
  echo "40 * * * * \$HOME/finance-heartbeat/run-local.sh >> \$HOME/finance-heartbeat/local.log 2>&1"
) | crontab -

echo "Setup done. Starting the first run now (a few minutes)..."
./run-local.sh daily
echo
echo "Dashboard: open it in Windows with:  explorer.exe \"\$(wslpath -w ~/finance-heartbeat/docs/index.html)\""
echo "Note: WSL only runs while a Ubuntu window is open, so keep one open for the schedule to fire."
