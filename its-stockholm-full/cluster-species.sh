for f in build/species/*10FU.fa; do 
    echo "--------------------------"; 
    echo "Processing $f ...";
    vsearch --cluster_size ${f} --id 0.97 --centroids ${f%.fa}.clustered.fa;
done
