#!/usr/bin/env python3
#
# Copyright (c) 2025 Seoul National University
#
# Permission is hereby granted, free of charge, to any person obtaining a copy
# of this software and associated documentation files (the "Software"), to deal
# in the Software without restriction, including without limitation the rights
# to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
# copies of the Software, and to permit persons to whom the Software is
# furnished to do so, subject to the following conditions:
#
# The above copyright notice and this permission notice shall be included in
# all copies or substantial portions of the Software.
#
# THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
# IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
# FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
# AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
# LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
# OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN
# THE SOFTWARE.
#

"""Export format generators for sequence data."""

from datetime import datetime


def generate_genbank_format(sequence, protein, metadata):
    """Generate GenBank format output."""
    genbank = []
    genbank.append(f"LOCUS       PLDesign_{datetime.now().strftime('%Y%m%d')}    {len(sequence)} bp    mRNA    linear   SYN {datetime.now().strftime('%d-%b-%Y').upper()}")
    genbank.append('DEFINITION  Optimized mRNA sequence by ParalinearDesign')
    genbank.append('ACCESSION   .')
    genbank.append('VERSION     .')
    genbank.append('KEYWORDS    .')
    genbank.append('SOURCE      synthetic construct')
    genbank.append('  ORGANISM  synthetic construct')
    genbank.append('FEATURES             Location/Qualifiers')
    genbank.append(f"     CDS             1..{len(protein)*3}")
    genbank.append('                     /product="optimized protein"')
    genbank.append('                     /translation="' + protein + '"')
    if len(sequence) > len(protein) * 3:
        genbank.append(f"     3'UTR           {len(protein)*3+1}..{len(sequence)}")
    genbank.append('ORIGIN')

    # Format sequence in GenBank style (60 chars per line, 10 char blocks)
    for i in range(0, len(sequence), 60):
        line_num = str(i + 1).rjust(9)
        seq_line = sequence[i:i+60].lower()
        formatted_seq = ' '.join([seq_line[j:j+10] for j in range(0, len(seq_line), 10)])
        genbank.append(f"{line_num} {formatted_seq}")

    genbank.append('//')

    return '\n'.join(genbank)


def generate_fasta_format(sequence, name='Optimized sequence'):
    """Generate FASTA format output."""
    return f">{name}\n{sequence}"


def generate_csv_format(results):
    """Generate CSV format output for results."""
    lines = ['sequence,structure,mfe,cai']
    for r in results:
        lines.append(f'"{r["sequence"]}","{r["structure"]}","{r["mfe"]}","{r["cai"]}"')
    return '\n'.join(lines)


def generate_json_export(data):
    """Generate JSON export data structure."""
    export_data = {
        'metadata': data.get('metadata', {}),
        'parameters': data.get('parameters', {}),
        'results': {
            'primary': data.get('results', {}).get('primary', {}),
            'statistics': data.get('results', {}).get('statistics', {}),
            'candidates': data.get('results', {}).get('candidates', [])
        }
    }
    return export_data