#!/bin/bash
# Claude Code status line:
#   model + plan | dir + git branch + lines +/- | context bar (threshold-colored, smooth Unicode) |
#   5-hour and weekly usage limits + resets | session cost | session duration

input=$(cat)

model=$(echo "$input" | jq -r '.model.display_name')
used=$(echo "$input" | jq -r '.context_window.used_percentage // 0')
five_pct=$(echo "$input" | jq -r '.rate_limits.five_hour.used_percentage // empty')
five_reset=$(echo "$input" | jq -r '.rate_limits.five_hour.resets_at // empty')
week_pct=$(echo "$input" | jq -r '.rate_limits.seven_day.used_percentage // empty')
week_reset=$(echo "$input" | jq -r '.rate_limits.seven_day.resets_at // empty')
cost=$(echo "$input" | jq -r '.cost.total_cost_usd // empty')
duration_ms=$(echo "$input" | jq -r '.cost.total_duration_ms // empty')
cwd=$(echo "$input" | jq -r '.workspace.current_dir // empty')

RESET=$'\033[0m'; DIM=$'\033[2m'; BOLD=$'\033[1m'
RED=$'\033[31m'; GREEN=$'\033[32m'; YELLOW=$'\033[33m'
BLUE=$'\033[34m'; MAGENTA=$'\033[35m'; CYAN=$'\033[36m'
SEP="${DIM} | ${RESET}"

segments=()

# --- Model + plan ---
# The plan isn't in the status line JSON; it's in Claude Code's login
# (subscriptionType and rateLimitTier, never the tokens): the credentials
# file on Linux, the Keychain on macOS. Cached for 6 hours, so the Keychain
# isn't asked on every refresh; on Linux a new login (a newer credentials
# file) also refreshes it.
# The login still uses the old plan names: "max" with the 20x tier is what
# is now called Ultra, "max" with 5x is now just Max (renamed 30 Oct 2026).
plan_cache="${XDG_CACHE_HOME:-$HOME/.cache}/claude-statusline/plan"
creds_file="$HOME/.claude/.credentials.json"
if [ -z "$(find "$plan_cache" -mmin -360 2>/dev/null)" ] ||
  { [ -f "$creds_file" ] && [ "$creds_file" -nt "$plan_cache" ]; }; then
  creds=$(cat "$creds_file" 2>/dev/null ||
    security find-generic-password -s "Claude Code-credentials" -w 2>/dev/null)
  plan=$(printf '%s' "$creds" | jq -r '
    .claudeAiOauth // empty |
    (.subscriptionType // "") as $t | (.rateLimitTier // "") as $r |
    if $t == "" then empty
    elif $t == "max" and ($r | test("20x")) then "Ultra"
    elif $t == "max" then "Max"
    else ($t | .[0:1] | ascii_upcase) + ($t | .[1:])
    end' 2>/dev/null)
  mkdir -p "$(dirname "$plan_cache")"
  printf '%s' "$plan" > "$plan_cache"
fi
plan=$(cat "$plan_cache" 2>/dev/null)
model_seg="${BOLD}${MAGENTA}🧠 ${model}${RESET}"
[ -n "$plan" ] && model_seg="${model_seg} ${DIM}${plan}${RESET}"
segments+=("$model_seg")

# --- Directory + git branch + uncommitted changes in the repo ---
# +added/-removed: tracked changes vs HEAD (staged and unstaged).
# ?N: untracked files. Both hidden when the working tree is clean.
if [ -n "$cwd" ] && [ -d "$cwd" ]; then
  dir_seg="${CYAN}📁 $(basename "$cwd")${RESET}"
  branch=$(git -C "$cwd" rev-parse --abbrev-ref HEAD 2>/dev/null)
  if [ -n "$branch" ]; then
    dir_seg="${dir_seg} ${DIM}⎇${RESET} ${BLUE}${branch}${RESET}"
    read -r la lr <<<"$(git -C "$cwd" diff HEAD --numstat 2>/dev/null |
      awk '{a+=$1; r+=$2} END {print a+0, r+0}')"
    untracked=$(git -C "$cwd" ls-files --others --exclude-standard 2>/dev/null | wc -l | tr -d ' ')
    if [ "${la:-0}" != "0" ] || [ "${lr:-0}" != "0" ]; then
      dir_seg="${dir_seg} ${GREEN}+${la}${RESET}${DIM}/${RESET}${RED}-${lr}${RESET}"
    fi
    [ "${untracked:-0}" != "0" ] && dir_seg="${dir_seg} ${YELLOW}?${untracked}${RESET}"
  fi
  segments+=("$dir_seg")
fi

# --- Context usage: smooth Unicode bar, colored by threshold ---
used_int=$(printf '%.0f' "$used")
[ "$used_int" -lt 0 ] 2>/dev/null && used_int=0
[ "$used_int" -gt 100 ] 2>/dev/null && used_int=100

if   [ "$used_int" -lt 50 ]; then bar_color=$GREEN
elif [ "$used_int" -lt 80 ]; then bar_color=$YELLOW
else                              bar_color=$RED
fi

bar_width=10
partials=("" "▏" "▎" "▍" "▌" "▋" "▊" "▉")
eighths=$(( used_int * bar_width * 8 / 100 ))
full=$(( eighths / 8 ))
rem=$(( eighths % 8 ))

bar=""
for ((i = 0; i < full; i++)); do bar="${bar}█"; done
[ "$rem" -gt 0 ] && bar="${bar}${partials[$rem]}"
pad=$(( bar_width - full - (rem > 0 ? 1 : 0) ))
for ((i = 0; i < pad; i++)); do bar="${bar}░"; done

segments+=("${bar_color}${bar} ${used_int}%${RESET}")

# --- 5-hour (session) usage limit with reset time ---
if [ -n "$five_pct" ]; then
  fp=$(printf '%.0f' "$five_pct")
  if   [ "$fp" -lt 50 ]; then fc=$GREEN
  elif [ "$fp" -lt 80 ]; then fc=$YELLOW
  else                        fc=$RED
  fi
  seg="${fc}5h: ${fp}%${RESET}"
  if [ -n "$five_reset" ]; then
    reset_fmt=$(date -d "@$five_reset" '+%H:%M' 2>/dev/null || date -r "$five_reset" '+%H:%M')
    seg="${seg}${DIM} (resets ${reset_fmt})${RESET}"
  fi
  segments+=("$seg")
fi

# --- Weekly usage limit with reset time ---
if [ -n "$week_pct" ]; then
  wp=$(printf '%.0f' "$week_pct")
  if   [ "$wp" -lt 50 ]; then wc=$GREEN
  elif [ "$wp" -lt 80 ]; then wc=$YELLOW
  else                        wc=$RED
  fi
  seg="${wc}7d: ${wp}%${RESET}"
  if [ -n "$week_reset" ]; then
    # GNU date (Debian) takes -d @epoch; BSD date (macOS) takes -r epoch.
    reset_fmt=$(date -d "@$week_reset" '+%a %b %d %H:%M' 2>/dev/null || date -r "$week_reset" '+%a %b %d %H:%M')
    seg="${seg}${DIM} (resets ${reset_fmt})${RESET}"
  fi
  segments+=("$seg")
fi

# --- Session cost, colored by spend ---
if [ -n "$cost" ] && [ "$cost" != "null" ]; then
  cost_fmt=$(awk -v c="$cost" 'BEGIN{ if (c < 0.1) printf "%.4f", c; else printf "%.2f", c }')
  cost_color=$(awk -v c="$cost" -v g="$GREEN" -v y="$YELLOW" -v r="$RED" \
    'BEGIN{ if (c < 2) print g; else if (c < 10) print y; else print r }')
  segments+=("${cost_color}💰 \$${cost_fmt}${RESET}")
fi

# --- Session duration ---
if [ -n "$duration_ms" ] && [ "$duration_ms" != "null" ]; then
  mins=$(( duration_ms / 60000 ))
  if [ "$mins" -ge 60 ]; then
    dur="$(( mins / 60 ))h $(( mins % 60 ))m"
  else
    dur="${mins}m"
  fi
  [ "$mins" -ge 1 ] && segments+=("${DIM}⏱ ${dur}${RESET}")
fi

# --- Join segments ---
out=""
for s in "${segments[@]}"; do
  if [ -z "$out" ]; then out="$s"; else out="${out}${SEP}${s}"; fi
done
printf "%s" "$out"
