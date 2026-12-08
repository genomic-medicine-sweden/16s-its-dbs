{
    seqs[n]=$4;
    n+=1
}

(fn!=$1 && n>1) { 
    print fn "\t[" n "]"; 

    if (n>=100) { 
        for (seq in seqs) { 
            outfile="build/species/" $1 ".fa"
            print ">" seq >> outfile
            print seqs[seq] >> outfile
        }
    };

    fn=$1;
    n=1;
    delete seqs
}
