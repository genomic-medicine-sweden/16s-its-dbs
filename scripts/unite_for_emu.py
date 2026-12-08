# This script generates input files for emu build-database from the UNITE ITS database.
# It takes a FASTA file from UNITE and outputs emu_input.fa, seq2tax.map and taxonomy.tsv.
# Taxids are dummy integers assigned to each unique taxonomic lineage, in order of first appearance in the FASTA file.
from Bio import SeqIO
import pandas as pd
import os
import argparse

parser = argparse.ArgumentParser(description="Generate input files from the UNITE database for `emu build-database`")
parser.add_argument("-f", "--input-fasta", required=True, help="FASTA file from the UNITE general FASTA release")
parser.add_argument("-n", "--db-name", required=True, help="database name to be added to the sequence IDs")
parser.add_argument("-o", "--outdir", required=True, help="output directory")
parser.add_argument("-s", "--sh", action="store_true", help="add UNITE species hypotheses accessions to species names")

args = parser.parse_args()
os.makedirs(args.outdir, exist_ok=True)

## define variables
tax_headers = ['superkingdom', 'phylum', 'class', 'order', 'family', 'genus', 'species']
if args.sh:
    tax_headers.append('SH')

output_records = []
file_type = "fasta"
seq_counter, tax_counter = 1, 1
seq_id_list, tax_id_list = [], []
tax_dict = {}

# gather dict of unique tax lineages and assign incremented tax_id
for record in SeqIO.parse(args.input_fasta, file_type):
    rid = record.id
    # FASTA header: >Trichoderma_pluripenicillatum|MN977788|SH1958183.10FU|refs|k__Fungi;p__Ascomycota;c__Sordariomycetes;o__Hypocreales;f__Hypocreaceae;g__Trichoderma;s__Trichoderma_pluripenicillatum
    tax_lineage = rid.split("|")[4]

    if args.sh:
        sh = rid.split("|")[2]
        tax_lineage = str(tax_lineage + "_" + sh + ";" + sh) # Ex: Trichoderma_pluripenicillatum_SH1958183.10FU

    # if new tax_lineage, add new entry
    if tax_lineage not in tax_dict:
        tax_dict[tax_lineage] = tax_counter
        tax_counter = tax_counter + 1

    # update seq_id info for new fasta file
    seq_id = f"{args.db_name}_{seq_counter}"
    record.id = seq_id
    seq_counter = seq_counter + 1
    seq_id_list.append(seq_id)
    tax_id_list.append(tax_dict[tax_lineage])
    output_records.append(record)

# write seq2tax map
SeqIO.write(output_records,f"{args.outdir}/emu_input.fa", "fasta")
seq_tax_df = pd.DataFrame({'seq_id':seq_id_list,
                            'tax_id':tax_id_list})


# write taxonomy lineage .tsv
seq_tax_df.to_csv(f"{args.outdir}/seq2tax.map", sep='\t', index=False)

taxonomy_df = pd.DataFrame({'tax_id':tax_dict.values(),
                            'lineage':tax_dict.keys()})
tax_temp_df = taxonomy_df['lineage'].str.split(';',n=7, expand=True)
tax_temp_df = tax_temp_df.rename(columns={0:'kingdom', 1:'phylum',
                                            2:'class', 3:'order',
                                            4:'family', 5:'genus',
                                            6:'species', 7:'SH'})
taxonomy_df[tax_headers] = tax_temp_df
taxonomy_df = taxonomy_df.drop(columns='lineage')

# remove rank labeling in tax rank names
for col in taxonomy_df.columns:
    if col not in ['tax_id', 'SH']:
        taxonomy_df[col] = taxonomy_df[col].apply(lambda x:x.split("__",1)[1])
taxonomy_df.to_csv(f"{args.outdir}/taxonomy.tsv", sep='\t', index=False)
