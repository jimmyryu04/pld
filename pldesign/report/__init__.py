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

"""Report generation package for ParalinearDesign optimization results."""

from datetime import datetime
from .metrics import (
    calculate_gc_content,
    calculate_local_gc_content,
    calculate_codon_frequencies,
    calculate_sequence_statistics,
    calculate_codon_adaptation_heatmap,
    calculate_initial_metrics,
    calculate_all_candidates_composition,
    calculate_rscu_values,
    check_restriction_sites,
    analyze_sequence_features
)
from .html_generator import generate_html_template


def get_package_version():
    """Get the package version."""
    try:
        import pldesign
        return pldesign.__version__
    except Exception:
        return 'unknown'


def generate_html_report(results, args, protein, utr3, start_time, end_time, command_line, sequence_id=None):
    """Generate HTML report for optimization results.

    Args:
        results: List of optimization results
        args: Command line arguments
        protein: Protein sequence
        utr3: 3' UTR sequence
        start_time: Start time of optimization
        end_time: End time of optimization
        command_line: Command line string
        sequence_id: Optional sequence ID from FASTA file
    """

    # Format duration in a friendly way
    duration = end_time - start_time
    total_seconds = int(duration.total_seconds())
    hours = total_seconds // 3600
    minutes = (total_seconds % 3600) // 60
    seconds = total_seconds % 60

    if hours > 0:
        duration_str = f'{hours}h {minutes}m {seconds}s'
    elif minutes > 0:
        duration_str = f'{minutes}m {seconds}s'
    else:
        duration_str = f'{seconds}s'

    # Prepare report data
    report_data = {
        'metadata': {
            'version': get_package_version(),
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'timestamp_iso': datetime.now().isoformat(),
            'command': command_line,
            'sequence_id': sequence_id
        },
        'task_info': {
            'protein_length': len(protein),
            'utr3_length': len(utr3),
            'num_candidates': len(results),
            'start_time': start_time.strftime('%Y-%m-%d %H:%M:%S'),
            'end_time': end_time.strftime('%Y-%m-%d %H:%M:%S'),
            'start_time_iso': start_time.isoformat(),
            'end_time_iso': end_time.isoformat(),
            'duration': duration_str,
            'duration_seconds': total_seconds
        },
        'parameters': {
            'lambda': args.ldlambda,
            'gamma': args.caigamma,
            'codon_usage_file': args.codonusagefile.name if hasattr(args.codonusagefile, 'name') else str(args.codonusagefile),
            'minimum_cai_weight': args.minimum_cai_weight,
            'minimum_rscu': args.minimum_rscu,
            'num_random_samples': args.num_random_samples,
            'random_seed_start': args.random_seed_start,
            'threads': args.threads,
            'exclude_start': args.exclude_start if hasattr(args, 'exclude_start') else 0
        }
    }

    # Get primary result
    primary_result = results[0] if results else None

    if primary_result:
        # Calculate initial metrics for comparison
        try:
            initial_metrics = calculate_initial_metrics(protein, report_data['parameters']['codon_usage_file'])
        except Exception:
            # If calculation fails, use placeholder values
            initial_metrics = {
                'mfe': 0,
                'cai': 0,
                'gc_content': 0
            }

        # Calculate optimized GC content
        cds_sequence = primary_result['sequence'][:len(protein)*3]
        opt_gc_content = calculate_gc_content(cds_sequence)

        # Calculate local metrics for visualization
        gc_positions, gc_values = calculate_local_gc_content(cds_sequence)

        # Calculate local GC content for initial sequence too
        initial_cds = initial_metrics['sequence'][:len(protein)*3]
        initial_gc_positions, initial_gc_values = calculate_local_gc_content(initial_cds)

        codon_positions, codon_freqs, codons = calculate_codon_frequencies(cds_sequence, protein, report_data['parameters']['codon_usage_file'])

        # Calculate sequence statistics
        seq_stats = calculate_sequence_statistics(cds_sequence)

        # Calculate nucleotide composition for all candidates
        all_compositions = calculate_all_candidates_composition(results, len(protein))

        # Calculate codon adaptation heatmap data - use all candidates if available
        candidates_for_heatmap = results if results else [primary_result]
        heatmap_data = calculate_codon_adaptation_heatmap(candidates_for_heatmap, protein, report_data['parameters']['codon_usage_file'])


        # Calculate RSCU values
        rscu_values, codon_counts = calculate_rscu_values(cds_sequence, protein, report_data['parameters']['codon_usage_file'])

        # Check restriction sites
        restriction_sites = check_restriction_sites(primary_result['sequence'])

        # Analyze sequence features
        sequence_features = analyze_sequence_features(primary_result['sequence'], protein)

        report_data['results'] = {
            'primary': {
                'sequence': primary_result['sequence'],
                'structure': primary_result['structure'],
                'mfe': primary_result['mfe'],
                'cai': primary_result['cai'],
                'gc_content': opt_gc_content
            },
            'initial': initial_metrics,
            'candidates': results if len(results) > 1 else [],
            'visualizations': {
                'gc_local': {
                    'positions': gc_positions,
                    'values': gc_values,
                    'initial_positions': initial_gc_positions,
                    'initial_values': initial_gc_values
                },
                'codons': {
                    'positions': codon_positions,
                    'frequencies': codon_freqs,
                    'codons': codons
                },
                'heatmap': heatmap_data,
                'compositions': all_compositions
            },
            'statistics': seq_stats,
            'protein': protein,
            'primary_sequence': {
                'sequence': primary_result['sequence'],
                'protein': protein
            },
            'rscu_analysis': {
                'rscu_values': rscu_values,
                'codon_counts': codon_counts
            },
            'restriction_sites': restriction_sites,
            'sequence_features': sequence_features
        }

    # Generate HTML
    html_content = generate_html_template(report_data)

    return html_content


# Export the main function
__all__ = ['generate_html_report']