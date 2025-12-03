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

from .codon_dfa import sanitize_sequences
from .codon_usage import reverse_translate_most_common
from .pldesign import ParalinearDesign
from . import CODON_USAGE_FILE as DEFAULT_CODONUSAGE
import pandas as pd
import argparse
import sys
import os
import re
from Bio import SeqIO
from datetime import datetime

def load_sequence_or_file(input_str, seq_type='protein', param_name='--protein'):
    """
    Load a sequence either directly from the string or from a FASTA file.

    Args:
        input_str: Input string (either sequence or filename)
        seq_type: 'protein' or 'nucleotide'
        param_name: Parameter name for error messages

    Returns:
        tuple: (sequence string (uppercase), sequence_id or None)
    """
    if not input_str:
        return '', None

    # Check if it's a valid sequence first
    input_upper = input_str.upper()

    if seq_type == 'protein':
        # Valid protein sequence: letters + * for stop
        valid_pattern = re.compile(r'^[A-Z*]+$')
        if valid_pattern.match(input_upper):
            return input_upper, None
    else:  # nucleotide
        # Valid nucleotide sequence: ACGTU (T will be converted to U)
        valid_pattern = re.compile(r'^[ACGTU]+$')
        test_seq = input_upper.replace('T', 'U')
        if valid_pattern.match(test_seq):
            return test_seq, None

    # Not a valid sequence, check if it's a file
    if os.path.isfile(input_str):
        try:
            # Try to load as FASTA
            records = list(SeqIO.parse(input_str, 'fasta'))

            if len(records) == 0:
                print(f'Error: No sequences found in file \'{input_str}\' for {param_name}',
                      file=sys.stderr)
                sys.exit(1)
            elif len(records) > 1:
                print(f'Error: Multiple sequences found in file \'{input_str}\' for {param_name}. '
                      f'Please provide a file with a single sequence.', file=sys.stderr)
                sys.exit(1)

            # Get the sequence and ID from the single record
            seq = str(records[0].seq).upper()
            seq_id = records[0].id

            # Validate the loaded sequence
            if seq_type == 'protein':
                valid_pattern = re.compile(r'^[A-Z*]+$')
                if not valid_pattern.match(seq):
                    print(f'Error: File \'{input_str}\' for {param_name} contains invalid protein sequence. '
                          f'Only standard amino acids and \'*\' for stop codon are allowed.', file=sys.stderr)
                    sys.exit(1)
            else:  # nucleotide
                seq = seq.replace('T', 'U')
                valid_pattern = re.compile(r'^[ACGU]+$')
                if not valid_pattern.match(seq):
                    print(f'Error: File \'{input_str}\' for {param_name} contains invalid nucleotide sequence. '
                          f'Only A, C, G, T/U are allowed.', file=sys.stderr)
                    sys.exit(1)

            print(f'Loaded {seq_type} sequence from file \'{input_str}\' for {param_name} ({len(seq)} {"aa" if seq_type == "protein" else "nt"})',
                  file=sys.stderr)
            return seq, seq_id

        except Exception as e:
            print(f'Error reading file \'{input_str}\' for {param_name}: {e}', file=sys.stderr)
            sys.exit(1)
    else:
        # Not a valid sequence and not a file
        if seq_type == 'protein':
            print(f'Error: {param_name} must be a valid protein sequence (amino acids + \'*\' for stop) '
                  f'or a path to a FASTA file containing a single protein sequence.', file=sys.stderr)
        else:
            print(f'Error: {param_name} must be a valid nucleotide sequence (A, C, G, T/U) '
                  f'or a path to a FASTA file containing a single nucleotide sequence.', file=sys.stderr)
        sys.exit(1)

def parse_arguments():
    parser = argparse.ArgumentParser(description='ParalinearDesign sequence optimization tool')

    # Argument groups
    input_output = parser.add_argument_group('Input/Output Options')
    optimization = parser.add_argument_group('Optimization Parameters')
    sampling = parser.add_argument_group('Random Sampling Options')
    adaptive = parser.add_argument_group('Adaptive Sampling Options')
    performance = parser.add_argument_group('Performance Options')

    # Input/output options
    input_output.add_argument('--protein', '-p', type=str, required=True,
                        help='Protein sequence or path to FASTA file')
    input_output.add_argument('--utr3', '-u', type=str, default='',
                        help='3\' UTR sequence or path to FASTA file')
    input_output.add_argument('--output', '-o', type=argparse.FileType('w'), default=sys.stdout,
                        help='Output file (default: stdout)')
    input_output.add_argument('--output-report', type=str, default=None,
                        help='Generate HTML report file')
    input_output.add_argument('--fasta', action='store_true',
                        help='Output in FASTA format')
    input_output.add_argument('--fasta-cds-only', action='store_true',
                        help='Output only CDS in FASTA format')
    input_output.add_argument('--allow-no-stop', action='store_true',
                        help='Allow sequences with no stop codon')
    input_output.add_argument('--skip-vienna-reevaluation', action='store_true',
                        help='Don\'t run ViennaRNA for folding reevaluation')
    input_output.add_argument('--quiet', '-q', action='store_true',
                        help='Suppress progress output')

    # Optimization parameters
    optimization.add_argument('--lambda', '-l', dest='ldlambda', type=float, default=1.0,
                        help='Lambda parameter for LinearDesign (default: 1.0)')
    optimization.add_argument('--gamma', '-g', dest='caigamma', type=float, default=1.0,
                        help='Gamma for CAI weight transformation (default: 1.0)')
    optimization.add_argument('--codonusagefile', '-c', type=argparse.FileType('r'), default=DEFAULT_CODONUSAGE,
                        help='LinearDesign codon usage file')
    optimization.add_argument('--minimum-cai-weight', type=float, default=0.0,
                        help='Don\'t use codons under this CAI weight (default: 0.0)')
    optimization.add_argument('--minimum-rscu', type=float, default=0.0,
                        help='Don\'t use codons under this RSCU (default: 0.0)')
    optimization.add_argument('--mask', '-m', action='append', default=[],
                        help='Mask regions in format "start5,end5,start3,end3"')
    optimization.add_argument('--exclude', action='append', default=[],
                        help='Exclude sequence patterns in optimized sequences '
                             '(e.g., "GAATTC")')
    optimization.add_argument('--exclude-start', type=int, default=0,
                        help='Exclude N residues from the beginning from optimization')

    # Random sampling options
    sampling.add_argument('--num-random-samples', '-r', type=int, default=1,
                        help='Number of random samples to generate')
    sampling.add_argument('--random-rejection-rate', type=float, default=0.01,
                        help='Rejection rate for random sampling (default: 0.01)')
    sampling.add_argument('--random-seed-start', type=int, default=0,
                        help='Starting random seed (default: 0)')
    sampling.add_argument('--dont-retry-on-failure', action='store_true',
                        help='Don\'t retry on LinearDesign error')

    # Adaptive sampling options
    adaptive.add_argument('--adaptive-sampling', type=int, default=0,
                        help='Number of adaptive sampling iterations (default: 0)')
    adaptive.add_argument('--adaptive-sampling-max-gap-size', type=int, default=2,
                        help='Maximum gap size for finding stems in adaptive masking (default: 2)')
    adaptive.add_argument('--adaptive-sampling-min-group-size', type=int, default=5,
                        help='Minimum size for groups in adaptive masking (default: 5)')
    adaptive.add_argument('--adaptive-sampling-max-group-size', type=int, default=8,
                        help='Maximum size for groups in adaptive masking (default: 8)')
    adaptive.add_argument('--adaptive-sampling-min-mask-regions', type=float, default=0.1,
                        help='Minimum fraction of mask regions (default: 0.1)')
    adaptive.add_argument('--adaptive-sampling-max-mask-regions', type=float, default=0.3,
                        help='Maximum fraction of mask regions (default: 0.3)')
    adaptive.add_argument('--adaptive-sampling-turnover-rate', type=float, default=0.3,
                        help='Turnover rate of masks in subsequent iterations (default: 0.3)')

    # Performance options
    performance.add_argument('--threads', '-t', type=int, default=1,
                        help='Number of threads to use (default: 1)')

    # Debugging options
    parser.add_argument('--prepare-ld-debug', action='store_true',
                        help=argparse.SUPPRESS)

    args = parser.parse_args()
    masks = ParalinearDesign.parse_masks(args.mask, args.exclude_start * 3)

    if masks and args.adaptive_sampling > 0:
        raise ValueError('Adaptive sampling and manual masking cannot be used '
                         'simultaneously.')

    if (args.num_random_samples > 1 and args.adaptive_sampling > 0 and
            args.random_rejection_rate < 0):
        raise ValueError('Random rejection rate must be set with a non-negative '
                         'probability when using multiple random samples.')

    return args, masks


def main():
    # Capture command line for report
    command_line = ' '.join(sys.argv)
    start_time = datetime.now()

    args, masks = parse_arguments()

    codonusage_filename = args.codonusagefile.name

    # Load sequences with automatic file detection
    protein, protein_id = load_sequence_or_file(args.protein, 'protein', '--protein')
    utr3, utr3_id = load_sequence_or_file(args.utr3, 'nucleotide', '--utr3')

    # Sanitize sequences
    protein, utr3 = sanitize_sequences(protein, utr3, args.allow_no_stop)

    exclude_start = args.exclude_start
    removed_nterm = removed_nterm_cds = ''
    if exclude_start > 0:
        removed_nterm = protein[:exclude_start]
        removed_nterm_cds = reverse_translate_most_common(removed_nterm, codonusage_filename)
        protein = protein[exclude_start:]

    adaptive_sampling_params = None
    if args.adaptive_sampling > 0:
        adaptive_sampling_params = {
            'iterations': args.adaptive_sampling,
            'max_gap_size': args.adaptive_sampling_max_gap_size,
            'min_group_size': args.adaptive_sampling_min_group_size,
            'max_group_size': args.adaptive_sampling_max_group_size,
            'min_mask_regions': args.adaptive_sampling_min_mask_regions,
            'max_mask_regions': args.adaptive_sampling_max_mask_regions,
            'turnover_rate': args.adaptive_sampling_turnover_rate,
        }

    debug_opts = {
        'prepare_ld_debug': args.prepare_ld_debug,
    }

    with ParalinearDesign(protein, utr3, args.ldlambda, args.caigamma, codonusage_filename,
                          args.exclude, args.minimum_cai_weight, args.minimum_rscu,
                          args.allow_no_stop, args.skip_vienna_reevaluation,
                          removed_nterm_cds, args.num_random_samples > 1 or args.quiet,
                          debug_opts) as ldenv:

        if args.num_random_samples == 1:
            r = ldenv.run(masks, args.random_rejection_rate if args.random_seed_start != 0 else 0,
                          args.random_seed_start, validate=True)
            res = [r]
        else:
            res = ldenv.run_parallel_sampling(args.num_random_samples, args.threads,
                                              masks, args.random_rejection_rate,
                                              args.random_seed_start,
                                              adaptive_sampling_params,
                                              validate=True,
                                              dont_retry_on_failure=args.dont_retry_on_failure,
                                              quiet=args.quiet)

    if args.fasta or args.fasta_cds_only:
        if args.fasta_cds_only:
            seqoutput_slice = slice(0, len(protein) * 3 + len(removed_nterm_cds))
        else:
            seqoutput_slice = slice(None)

        # Use sequence ID if available, otherwise default to opt_
        seq_prefix = protein_id if protein_id else 'opt'

        for i, r in enumerate(res):
            if len(res) == 1 and protein_id:
                # Single result with ID: use just the ID
                print(f'>{protein_id} mfe={r["mfe"]} cai={r["cai"]}', file=args.output)
            else:
                # Multiple results or no ID: use prefix with number
                print(f'>{seq_prefix}_{i+1} mfe={r["mfe"]} cai={r["cai"]}', file=args.output)
            print(r['sequence'][seqoutput_slice], file=args.output)
    else:
        output_columns = ['sequence', 'structure', 'mfe', 'cai']
        pd.DataFrame(res)[output_columns].to_csv(args.output, index=False)

    # Generate HTML report if requested
    if args.output_report:
        end_time = datetime.now()
        from .report import generate_html_report
        html_content = generate_html_report(
            res, args, removed_nterm + protein, utr3, start_time, end_time,
            command_line, protein_id
        )
        with open(args.output_report, 'w') as f:
            f.write(html_content)
        print(f'HTML report saved to {args.output_report}', file=sys.stderr)

    print('Optimization finished.', file=sys.stderr)

if __name__ == '__main__':
    main()
