seqkit fx2tab full_uniteinsd_20261120.fa | awk -F'[\t|]' '{ print $3 "|" $1 "|" $2 "|" $4 }' | sort > full_uniteinsd_20261120.sorted.fa
