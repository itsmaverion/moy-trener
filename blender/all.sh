# all.sh <папка> <размер> <сэмплы> <кадров> id... : две очереди параллельно
PY=/tmp/claude-0/s/580028725571/scratchpad/bl/v/bin/python; O=$1; R=$2; Q=$3; N=$4; shift 4; a=(); b=(); i=0; for x in "$@"; do ((i++%2)) && a+=($x) || b+=($x); done
for l in "${a[*]}" "${b[*]}"; do [ -n "$l" ] && $PY run.py sheet $O $R $Q $N $l 2>&1 | grep -E "ERR|Error|line [0-9]" & done; wait
