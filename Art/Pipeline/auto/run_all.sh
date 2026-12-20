cd "$(dirname "$0")"
for n in loup blob taupe boss2; do python auto_gen.py specs/$n.json --stage all >> run_all.log 2>&1; done
echo ALLDONE >> run_all.log
