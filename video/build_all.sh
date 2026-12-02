#!/usr/bin/env bash
# Full-screen low-RAM video build monitor & runner (Chromebook 2GB safe)
# Usage: ./video/build_all.sh [--resume]

set -u

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$REPO_ROOT"

export PATH="/usr/local/texlive/2026/bin/x86_64-linux:$HOME/.local/bin:$PATH"
export RST_FFMPEG_THREADS="${RST_FFMPEG_THREADS:-2}"
export OMP_NUM_THREADS="${OMP_NUM_THREADS:-2}"
export OPENBLAS_NUM_THREADS="${OPENBLAS_NUM_THREADS:-2}"

PY_BIN="video/.venv/bin/python"
LOG_DIR="video/renders"
LOG_FILE="$LOG_DIR/build_all.log"
mkdir -p "$LOG_DIR"

RESUME=0
if [[ "${1:-}" == "--resume" ]]; then
  RESUME=1
fi

if [[ ! -x "$PY_BIN" ]]; then
  echo "ERROR: $PY_BIN not found. Create video/.venv first."
  exit 1
fi

# Ordered pipeline stages: "Label|Command"
STAGES=(
  "Fetch fonts & archival images|$PY_BIN video/tools/scripts/fetch_assets.py"
  "Synthesize & mix audio tracks|$PY_BIN video/tools/scripts/generate_audio.py"
  "Clean zero-byte SVG cache|find video/renders -name '*.svg' -type f -size 0 -delete"
  "Render short-form (9:16, ~54s)|$PY_BIN -u video/tools/scripts/build_videos.py --short"
  "Render long-form scene01 (1/8)|$PY_BIN -u video/tools/scripts/build_videos.py --long --scenes scene01 --no-assemble"
  "Render long-form scene02 (2/8)|$PY_BIN -u video/tools/scripts/build_videos.py --long --scenes scene02 --no-assemble"
  "Render long-form scene03 (3/8)|$PY_BIN -u video/tools/scripts/build_videos.py --long --scenes scene03 --no-assemble"
  "Render long-form scene04 (4/8)|$PY_BIN -u video/tools/scripts/build_videos.py --long --scenes scene04 --no-assemble"
  "Render long-form scene05 (5/8)|$PY_BIN -u video/tools/scripts/build_videos.py --long --scenes scene05 --no-assemble"
  "Render long-form scene06 (6/8)|$PY_BIN -u video/tools/scripts/build_videos.py --long --scenes scene06 --no-assemble"
  "Render long-form scene07 (7/8)|$PY_BIN -u video/tools/scripts/build_videos.py --long --scenes scene07 --no-assemble"
  "Render long-form scene08 (8/8)|$PY_BIN -u video/tools/scripts/build_videos.py --long --scenes scene08 --no-assemble"
  "Assemble & mux long-form MP4|$PY_BIN -u video/tools/scripts/build_videos.py --long --skip-existing"
  "Run QA tests & verify MP4s|$PY_BIN -m unittest discover -s video/tests -v && ffprobe -v error -show_entries format=duration,size -show_entries stream=codec_name,width,height,r_frame_rate -of default=noprint_wrappers=1 video/exports/rst-short-form.mp4 && ffprobe -v error -show_entries format=duration,size -show_entries stream=codec_name,width,height,r_frame_rate -of default=noprint_wrappers=1 video/exports/rst-long-form.mp4"
)

TOTAL_STAGES=${#STAGES[@]}
declare -a STAGE_STATUS
declare -a STAGE_ELAPSED
for ((i=0; i<TOTAL_STAGES; i++)); do
  STAGE_STATUS[$i]="WAIT"
  STAGE_ELAPSED[$i]="--"
done

: > "$LOG_FILE"
START_EPOCH=$(date +%s)
CHILD_PID=""
IN_ALT_SCREEN=0
ORIG_STTY=""
LOG_OFFSET=0
USER_ABORT=0

# Colors (safe monochrome + subtle semantic accents)
C_RESET="\033[0m"
C_BOLD="\033[1m"
C_DIM="\033[2m"
C_WHITE="\033[97m"
C_GREEN="\033[92m"
C_YELLOW="\033[93m"
C_RED="\033[91m"
C_CYAN="\033[96m"
C_INV="\033[7m"

cleanup() {
  local rc=$?
  if [[ -n "$CHILD_PID" ]] && kill -0 "$CHILD_PID" 2>/dev/null; then
    kill -TERM "$CHILD_PID" 2>/dev/null || true
    wait "$CHILD_PID" 2>/dev/null || true
  fi
  if [[ "$IN_ALT_SCREEN" -eq 1 ]]; then
    printf "\033[?1006l\033[?1000l" 2>/dev/null || true
    tput rmcup 2>/dev/null || printf "\033[?1049l"
    tput cnorm 2>/dev/null || printf "\033[?25h"
    IN_ALT_SCREEN=0
  fi
  if [[ -n "$ORIG_STTY" ]]; then
    stty "$ORIG_STTY" 2>/dev/null || true
  fi
  exit "$rc"
}
trap cleanup INT TERM EXIT

# Track CPU delta from /proc/stat
PREV_IDLE=0
PREV_TOTAL=0
if [[ -r /proc/stat ]]; then
  read -r _ u n s id io irq sirq st _ < /proc/stat
  PREV_IDLE=$((id + io))
  PREV_TOTAL=$((u + n + s + id + io + irq + sirq + st))
fi

get_cpu_pct() {
  if [[ ! -r /proc/stat ]]; then
    echo 0
    return
  fi
  read -r _ u n s id io irq sirq st _ < /proc/stat
  local idle=$((id + io))
  local total=$((u + n + s + id + io + irq + sirq + st))
  local dt=$((total - PREV_TOTAL))
  local di=$((idle - PREV_IDLE))
  PREV_IDLE=$idle
  PREV_TOTAL=$total
  if [[ $dt -le 0 ]]; then
    echo 0
  else
    echo $(( (100 * (dt - di)) / dt ))
  fi
}

fmt_hms() {
  local s=$1
  printf "%02d:%02d:%02d" $((s/3600)) $(((s%3600)/60)) $((s%60))
}

draw_bar() {
  local pct=$1
  local width=$2
  local color=$3
  (( pct < 0 )) && pct=0
  (( pct > 100 )) && pct=100
  local filled=$(( (pct * width) / 100 ))
  local empty=$(( width - filled ))
  local fill_str="" empty_str=""
  (( filled > 0 )) && fill_str=$(printf "%${filled}s" "" | tr ' ' '|')
  (( empty > 0 )) && empty_str=$(printf "%${empty}s" "" | tr ' ' '.')
  printf "[${color}%s${C_DIM}%s${C_RESET}] %3d%%" "$fill_str" "$empty_str" "$pct"
}

render_dashboard() {
  local cur_idx=$1
  local done_count=$2
  local now=$(date +%s)
  local elapsed=$((now - START_EPOCH))
  local cols lines
  cols=$(tput cols 2>/dev/null || echo 100)
  lines=$(tput lines 2>/dev/null || echo 36)
  local max_w=$((cols - 2))
  (( max_w < 60 )) && max_w=60

  local cpu_pct mem_total_kb mem_avail_kb mem_used_kb mem_pct swap_free_mb load_str disk_str cores
  cpu_pct=$(get_cpu_pct)
  cores=$(nproc 2>/dev/null || echo "?")
  load_str=$(awk '{printf "%s %s %s", $1, $2, $3}' /proc/loadavg 2>/dev/null || echo "--")
  mem_total_kb=$(awk '/^MemTotal:/ {print $2}' /proc/meminfo)
  mem_avail_kb=$(awk '/^MemAvailable:/ {print $2}' /proc/meminfo)
  swap_free_mb=$(awk '/^SwapTotal:/ {print int($2/1024)}' /proc/meminfo)
  mem_used_kb=$((mem_total_kb - mem_avail_kb))
  mem_pct=$(( (100 * mem_used_kb) / (mem_total_kb > 0 ? mem_total_kb : 1) ))
  local mem_used_gb mem_tot_gb mem_avail_mb
  mem_used_gb=$(awk -v k="$mem_used_kb" 'BEGIN {printf "%.2fG", k/1048576}')
  mem_tot_gb=$(awk -v k="$mem_total_kb" 'BEGIN {printf "%.2fG", k/1048576}')
  mem_avail_mb=$((mem_avail_kb / 1024))
  disk_str=$(df -h . 2>/dev/null | awk 'NR==2 {printf "%s free (%s)", $4, $5}')

  local cpu_col="$C_GREEN"
  (( cpu_pct >= 75 )) && cpu_col="$C_YELLOW"
  (( cpu_pct >= 92 )) && cpu_col="$C_RED"

  local mem_col="$C_GREEN"
  (( mem_pct >= 65 )) && mem_col="$C_YELLOW"
  (( mem_pct >= 82 )) && mem_col="$C_RED"

  local ov_pct=$(( (done_count * 100) / TOTAL_STAGES ))

  # Move cursor home without full screen clear to avoid flicker
  printf "\033[H"

  local hdr_left=" RST // VIDEO PIPELINE MONITOR (LOW-RAM PROFILE)"
  local hdr_right="ELAPSED $(fmt_hms "$elapsed") "
  local pad_len=$((cols - ${#hdr_left} - ${#hdr_right}))
  (( pad_len < 1 )) && pad_len=1
  printf "${C_INV}${C_BOLD}%s%*s%s${C_RESET}\033[K\n" "$hdr_left" "$pad_len" "" "$hdr_right"

  printf " CPU (%s cores) : %s   Load: %s\033[K\n" "$cores" "$(draw_bar "$cpu_pct" 22 "$cpu_col")" "$load_str"
  printf " RAM (Low-Mem)  : %s   %s / %s (Avail %dM | Swap %dM)\033[K\n" "$(draw_bar "$mem_pct" 22 "$mem_col")" "$mem_used_gb" "$mem_tot_gb" "$mem_avail_mb" "$swap_free_mb"
  printf " Disk / Overall : %s   Disk: %s\033[K\n" "$(draw_bar "$ov_pct" 22 "$C_WHITE")" "$disk_str"

  local rule
  rule=$(printf "%${cols}s" "" | tr ' ' '-')
  printf "${C_DIM}%s${C_RESET}\033[K\n" "$rule"

  # Mini htop process snapshot
  printf "${C_BOLD} %-7s %-6s %-6s %-9s %-s${C_RESET}\033[K\n" "PID" "CPU%" "MEM%" "RSS" "PROCESS (TOP MEMORY)"
  ps -eo pid=,pcpu=,pmem=,rss=,comm= --sort=-rss 2>/dev/null | head -n 4 | while read -r pid cpu pmem rss comm; do
    local rss_mb=$((rss / 1024))
    printf " %-7s %-6s %-6s %5d MB  %-.*s\033[K\n" "$pid" "$cpu" "$pmem" "$rss_mb" $((max_w - 34)) "$comm"
  done

  printf "${C_DIM}%s${C_RESET}\033[K\n" "$rule"
  printf "${C_BOLD} PIPELINE STAGES (%d/%d COMPLETE)${C_RESET}\033[K\n" "$done_count" "$TOTAL_STAGES"

  local j
  for ((j=0; j<TOTAL_STAGES; j++)); do
    local label="${STAGE_STATUS[$j]}"
    local name="${STAGES[$j]%%|*}"
    local st_dur="${STAGE_ELAPSED[$j]}"
    local badge_col="$C_DIM"
    local text_col="$C_DIM"
    case "$label" in
      DONE) badge_col="$C_GREEN"; text_col="$C_WHITE" ;;
      SKIP) badge_col="$C_CYAN"; text_col="$C_DIM" ;;
      RUN ) badge_col="$C_YELLOW"; text_col="${C_BOLD}${C_WHITE}" ;;
      FAIL) badge_col="$C_RED"; text_col="$C_RED" ;;
    esac
    printf "  ${badge_col}[%-4s]${C_RESET} ${text_col}%-*.*s${C_RESET} ${C_DIM}%8s${C_RESET}\033[K\n" "$label" $((max_w - 20)) $((max_w - 20)) "$name" "$st_dur"
  done

  local used_rows=$((12 + TOTAL_STAGES + 2))
  local log_rows=$((lines - used_rows - 2))
  (( log_rows < 3 )) && log_rows=3

  local -a filtered_lines=()
  if [[ -s "$LOG_FILE" ]]; then
    mapfile -t filtered_lines < <(
      tail -n 2000 "$LOG_FILE" \
        | awk -v repo="$REPO_ROOT/" '{
            gsub(/\033\[[0-9;]*[A-Za-z]/, "")
            sub(/^.*\r/, "")
            gsub(repo, "./")
            gsub(/^[[:space:]]+|[[:space:]]+$/, "")
            if ($0 == "" || $0 ~ /^(Manim Community v|Reading config file|\[[0-9]{2}\/[0-9]{2}\/[0-9]{2})/) next
            if ($0 ~ /(partial_movie_files|site-packages|\.cfg.?$|utils\.py:|scene_file_writer\.py:)/) next
            if ($0 ~ /^[0-9a-f_]{8,}(\.mp4)?\x27?$/ || (length($0) < 28 && $0 !~ /^(===|OK|RAN |Built|Wrote|\+ )/)) next
            print
          }'
    )
  fi

  local total_filtered=${#filtered_lines[@]}
  local max_off=$(( total_filtered > log_rows ? total_filtered - log_rows : 0 ))
  (( LOG_OFFSET > max_off )) && LOG_OFFSET=$max_off
  (( LOG_OFFSET < 0 )) && LOG_OFFSET=0

  printf "${C_DIM}%s${C_RESET}\033[K\n" "$rule"
  if [[ "$LOG_OFFSET" -gt 0 ]]; then
    printf "${C_BOLD} LOG HISTORY (%s)${C_RESET}  ${C_YELLOW}[SCROLL -%dL / %dL | G: live]${C_RESET}\033[K\n" "$LOG_FILE" "$LOG_OFFSET" "$total_filtered"
  else
    printf "${C_BOLD} LIVE LOG (%s)${C_RESET}  ${C_GREEN}[LIVE | %dL]${C_RESET}\033[K\n" "$LOG_FILE" "$total_filtered"
  fi

  local start=$(( total_filtered - log_rows - LOG_OFFSET ))
  (( start < 0 )) && start=0

  local shown=0
  local k line lcol
  for ((k = start; k < start + log_rows && k < total_filtered; k++)); do
    line="${filtered_lines[$k]}"
    lcol="$C_DIM"
    if [[ "$line" =~ ^===\ \[ ]]; then
      lcol="$C_CYAN"
    elif [[ "$line" =~ (ERROR|FAIL|Traceback|Exception|FileNotFoundError) ]]; then
      lcol="$C_RED"
    elif [[ "$line" =~ (WARNING|Animation\ |Rendering|frame=[[:space:]]*[0-9]) ]]; then
      lcol="$C_YELLOW"
    elif [[ "$line" =~ (\[IMG\ OK\]|\[SKIP|Built\ |Wrote\ |complete|File\ ready|RAN\ |OK$) ]]; then
      lcol="$C_GREEN"
    fi
    printf " ${lcol}%-.*s${C_RESET}\033[K\n" "$max_w" "$line"
    shown=$((shown + 1))
  done
  while (( shown < log_rows )); do
    printf "\033[K\n"
    shown=$((shown + 1))
  done
  printf "${C_INV} Up/Down/Wheel: scroll log  PgUp/PgDn: page  G: live  q/Ctrl-C: stop %*s${C_RESET}\033[J" "$((cols > 68 ? cols - 68 : 0))" ""
}

handle_key_wait() {
  local key="" esc="" seq="" ch=""
  IFS= read -rsn1 -t 0.85 key || return 0
  if [[ "$key" == $'\033' ]]; then
    IFS= read -rsn1 -t 0.03 esc || return 0
    if [[ "$esc" == "[" || "$esc" == "O" ]]; then
      while IFS= read -rsn1 -t 0.02 ch; do
        seq+="$ch"
        if [[ "$ch" =~ [A-Za-z~] ]]; then
          break
        fi
      done
      case "$seq" in
        A|OA|5~) (( LOG_OFFSET += (seq == "5~" ? 10 : 3) )) ;;
        B|OB|6~)
          (( LOG_OFFSET -= (seq == "6~" ? 10 : 3) ))
          (( LOG_OFFSET < 0 )) && LOG_OFFSET=0
          ;;
        F|4~) LOG_OFFSET=0 ;;
        H|1~) LOG_OFFSET=999999 ;;
        \<64\;*) (( LOG_OFFSET += 3 )) ;;
        \<65\;*)
          (( LOG_OFFSET -= 3 ))
          (( LOG_OFFSET < 0 )) && LOG_OFFSET=0
          ;;
      esac
    fi
  else
    case "$key" in
      k|K) (( LOG_OFFSET += 2 )) ;;
      j|J)
        (( LOG_OFFSET -= 2 ))
        (( LOG_OFFSET < 0 )) && LOG_OFFSET=0
        ;;
      u|U) (( LOG_OFFSET += 10 )) ;;
      d|D)
        (( LOG_OFFSET -= 10 ))
        (( LOG_OFFSET < 0 )) && LOG_OFFSET=0
        ;;
      G) LOG_OFFSET=0 ;;
      g) LOG_OFFSET=999999 ;;
      q|Q) USER_ABORT=1 ;;
    esac
  fi
}

should_skip_stage() {
  local idx=$1
  [[ "$RESUME" -ne 1 ]] && return 1
  case "$idx" in
    1) [[ -s "video/assets/audio/long_form_master.wav" && -s "video/assets/audio/short_form_master.wav" && -s "video/assets/audio/timing_manifest.json" ]] ;;
    3) [[ -s "video/exports/rst-short-form.mp4" ]] ;;
    4|5|6|7|8|9|10|11)
      local snum=$((idx - 3))
      [[ -s "video/renders/long-form/scene0${snum}_norm.mp4" ]]
      ;;
    12) [[ -s "video/exports/rst-long-form.mp4" ]] ;;
    *) return 1 ;;
  esac
}

# Enter alternate full-screen TUI cleanly when attached to a TTY
if [[ -t 1 ]]; then
  ORIG_STTY=$(stty -g 2>/dev/null || true)
  stty -echo -icanon min 0 time 0 2>/dev/null || true
  tput smcup 2>/dev/null || printf "\033[?1049h"
  tput civis 2>/dev/null || printf "\033[?25l"
  printf "\033[?1000h\033[?1006h" 2>/dev/null || true
  IN_ALT_SCREEN=1
fi

DONE_COUNT=0
FAILED_STAGE=""

for ((i=0; i<TOTAL_STAGES; i++)); do
  name="${STAGES[$i]%%|*}"
  cmd="${STAGES[$i]#*|}"

  if should_skip_stage "$i"; then
    STAGE_STATUS[$i]="SKIP"
    STAGE_ELAPSED[$i]="cached"
    DONE_COUNT=$((DONE_COUNT + 1))
    render_dashboard "$i" "$DONE_COUNT"
    continue
  fi

  STAGE_STATUS[$i]="RUN "
  t0=$(date +%s)
  {
    echo ""
    echo "=== [$((i+1))/$TOTAL_STAGES] $name ==="
  } >> "$LOG_FILE"

  NO_COLOR=1 TERM=dumb COLUMNS=160 bash -c "$cmd" >> "$LOG_FILE" 2>&1 &
  CHILD_PID=$!

  while kill -0 "$CHILD_PID" 2>/dev/null; do
    t_now=$(date +%s)
    STAGE_ELAPSED[$i]=$(fmt_hms $((t_now - t0)))
    if [[ "$IN_ALT_SCREEN" -eq 1 ]]; then
      render_dashboard "$i" "$DONE_COUNT"
      handle_key_wait
      if [[ "$USER_ABORT" -eq 1 ]]; then
        kill -TERM "$CHILD_PID" 2>/dev/null || true
        break
      fi
    else
      sleep 1
    fi
  done

  wait "$CHILD_PID"
  rc=$?
  CHILD_PID=""
  if [[ "$USER_ABORT" -eq 1 ]]; then
    STAGE_STATUS[$i]="FAIL"
    FAILED_STAGE="Stopped by user at $name"
    break
  fi
  t1=$(date +%s)
  STAGE_ELAPSED[$i]=$(fmt_hms $((t1 - t0)))

  if [[ $rc -ne 0 ]]; then
    STAGE_STATUS[$i]="FAIL"
    FAILED_STAGE="$name (exit $rc)"
    if [[ "$IN_ALT_SCREEN" -eq 1 ]]; then
      render_dashboard "$i" "$DONE_COUNT"
      sleep 2
    fi
    break
  fi

  STAGE_STATUS[$i]="DONE"
  DONE_COUNT=$((DONE_COUNT + 1))
  if [[ "$IN_ALT_SCREEN" -eq 1 ]]; then
    render_dashboard "$i" "$DONE_COUNT"
  fi
done

# Exit alternate screen and print concise summary cleanly
if [[ "$IN_ALT_SCREEN" -eq 1 ]]; then
  tput rmcup 2>/dev/null || printf "\033[?1049l"
  tput cnorm 2>/dev/null || printf "\033[?25h"
  IN_ALT_SCREEN=0
fi

if [[ -z "$FAILED_STAGE" ]] && [[ ! -s "video/exports/rst-short-form.mp4" || ! -s "video/exports/rst-long-form.mp4" ]]; then
  FAILED_STAGE="Expected MP4 outputs missing in video/exports/"
fi

TOTAL_ELAPSED=$(fmt_hms $(($(date +%s) - START_EPOCH)))
echo "================================================================="
echo "RST Video Build Summary (Elapsed: $TOTAL_ELAPSED)"
if [[ -n "$FAILED_STAGE" ]]; then
  echo "STATUS: FAILED at stage: $FAILED_STAGE"
  echo "Check log: $LOG_FILE"
  echo "--- Last 25 log lines ---"
  tail -n 25 "$LOG_FILE"
  exit 1
fi

echo "STATUS: ALL $TOTAL_STAGES STAGES COMPLETED"
ls -lh video/exports/rst-short-form.mp4 video/exports/rst-long-form.mp4 2>/dev/null || true
echo "Full log: $LOG_FILE"
echo "================================================================="
