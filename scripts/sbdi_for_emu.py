# This script generates input files for emu build-database from the SBDI Sativa 16S GTDB database.
# It takes an assignTaxonomy FASTA file from SBDI and outputs emu_input.fa, seq2tax.map and taxonomy.tsv.
# Taxids are dummy integers assigned to each unique taxonomic lineage, in order of first appearance in the FASTA file.
import os
import csv
from Bio import SeqIO
import pandas as pd
import argparse

parser = argparse.ArgumentParser(description="Generate input files from the SBDI Sativa curated 16S GTDB database for `emu build-database`")
parser.add_argument("-f", "--input-fasta", required=True, help="FASTA file from the SBDI Sativa 16S GTDB database")
parser.add_argument("-n", "--db-name", required=True, help="database name to be added to the sequence IDs")
parser.add_argument("-o", "--outdir", required=True, help="output directory")
parser.add_argument("-a", "--include-archaea", action="store_true", help="include archaea (default = bacteria only)")

args = parser.parse_args()
os.makedirs(args.outdir, exist_ok=True)


tax_headers = ['superkingdom', 'phylum', 'class', 'order', 'family', 'genus', 'species'] 

sbdi_output_records, sbdi_seqid_list, taxid_list = [], [], []
sbdi_seq_counter, tax_counter  = 1,1
tax_dict = {}

def update_seq_id_info(database_name, seq_counter):
    """Update sequence id with database name and sequence counter"""
    seq_id = f"{database_name}:{seq_counter}"
    return seq_id


##### SBDI database #####
for record in SeqIO.parse(args.input_fasta, "fasta"):

    if args.include_archaea or record.id.startswith("Bacteria"):
        tax_lineage = record.description
        n_ranks = tax_lineage.count(";") + 1
        if n_ranks == 8:
        # for Sativa < v12
        # example: Bacteria;Bacteria;Pseudomonadota;Gammaproteobacteria;Enterobacterales;Enterobacteriaceae;Escherichia;Escherichia coli
            ranks = tax_lineage.split(";")
            if ranks[0] == ranks[1]:
                # remove domain which is repeated as the two first ranks
                tax_lineage = ";".join(ranks[1:])
            else:
                raise ValueError(f"Unexpected taxonomy lineage with 8 ranks: {tax_lineage}")
        elif n_ranks != 7:
            raise ValueError(f"Unexpected number of ranks ({n_ranks}) in sequence header: {record.description}")

        # update information for new fasta file
        record.id = update_seq_id_info(args.db_name, sbdi_seq_counter)
        record.description = tax_lineage
        sbdi_seqid_list.append(record.id)

        if tax_lineage not in tax_dict:
            tax_dict[tax_lineage] = tax_counter # assign dummy taxid
            tax_counter += 1

        taxid_list.append(tax_dict[tax_lineage])
        sbdi_output_records.append(record)
        sbdi_seq_counter += 1

# Write fasta file
SeqIO.write(sbdi_output_records, os.path.join(args.outdir, "emu_input.fa"), "fasta")
# example >sbdi:178629 Bacteria;Pseudomonadota;Gammaproteobacteria;Enterobacterales;Enterobacteriaceae;Escherichia;Escherichia coli

# Write seq2tax map
with open(os.path.join(args.outdir, "seq2tax.map"), "w") as f:
    writer = csv.writer(f, delimiter="\t")
    writer.writerows(zip(sbdi_seqid_list, taxid_list))
# example: sbdi:1	1

# Write taxonomy lineage .tsv
taxonomy_df = pd.DataFrame({'tax_id':tax_dict.values(),
                            'lineage':tax_dict.keys()})
# tax_id  lineage
# 66307   Bacteria;Pseudomonadota;Gammaproteobacteria;Enterobacterales;Enterobacteriaceae;Escherichia;Escherichia coli

tax_temp_df = taxonomy_df['lineage'].str.split(pat=';',n=6, expand=True)

tax_temp_df.columns = tax_headers
taxonomy_df = pd.concat([taxonomy_df[['tax_id']], tax_temp_df[tax_headers[::-1]]], axis=1) # reverse columns order similar to emu default database

taxonomy_df.to_csv(f"{args.outdir}/taxonomy.tsv", sep='\t', index=False)
# tax_id	species	genus	family	order	class	phylum	superkingdom
# 66307	Escherichia coli	Escherichia	Enterobacteriaceae	Enterobacterales	Gammaproteobacteria	Pseudomonadota	Bacteria
