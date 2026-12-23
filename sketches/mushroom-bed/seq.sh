cd "$(dirname "$0")"
mkdir -p seq
for i in $(seq 0 41); do
 read g r <<<$(python3 -c "i=$i;t=i/41;print(round(3*t**.92,4),round(-24+44*t,2))")
 f=$(printf seq/f%02d.png $i); [ -s $f ] || ${PYTHON:-python3} -I block.py -- $g "$PWD/$f" 880 24 $r >/dev/null 2>&1
done; echo finished
