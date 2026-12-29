#!/bin/bash
# Lists the fastest-rising new GitHub repositories. Usage: find_repos.sh [topic words]
# Prints: repo, stars, created, last push, language, description (tab separated).
set -e
EXTRA="$*"
d(){ date -u -d "$1 days ago" +%F; }
q(){ gh api -X GET search/repositories -f q="$1" -f sort=stars -f order=desc -f per_page="$2" \
  --jq '.items[] | [.full_name,.stargazers_count,.created_at[0:10],.pushed_at[0:10],(.language//"-"),((.description//"")[0:140])] | @tsv'; sleep 2; }
echo "## Created in the last 7 days";  q "created:>$(d 7) stars:>300 $EXTRA" 25
echo "## Created in the last 30 days"; q "created:>$(d 30) stars:>1500 $EXTRA" 30
echo "## Created in the last 90 days"; q "created:>$(d 90) stars:>5000 $EXTRA" 30
