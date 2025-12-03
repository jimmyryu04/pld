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

"""Metrics calculation functions for sequence analysis."""

import numpy as np
from collections import Counter


def calculate_gc_content(sequence):
    """Calculate GC content percentage of a sequence."""
    sequence = sequence.upper()
    gc_count = sequence.count('G') + sequence.count('C')
    return (gc_count / len(sequence)) * 100 if sequence else 0


def calculate_local_gc_content(sequence, window_size=50, step=1):
    """Calculate GC content in sliding windows."""
    sequence = sequence.upper()
    positions = []
    gc_values = []

    for i in range(0, len(sequence) - window_size + 1, step):
        window = sequence[i:i + window_size]
        gc_count = window.count('G') + window.count('C')
        gc_percent = (gc_count / window_size) * 100
        positions.append(i + window_size // 2)  # Center of window
        gc_values.append(gc_percent)

    return positions, gc_values


def calculate_codon_frequencies(sequence, protein, codon_usage_file=None):
    """Calculate codon frequency at each position."""
    positions = []
    frequencies = []
    codons = []

    # Get codon usage data if available
    codon_freq_map = {}
    if codon_usage_file:
        try:
            from ..codon_usage import get_codon_frequencies
            codon_freq_map = get_codon_frequencies(codon_usage_file)
        except Exception:
            pass

    # Split into codons
    for i in range(0, min(len(sequence), len(protein) * 3), 3):
        if i + 3 <= len(sequence):
            codon = sequence[i:i+3]
            codons.append(codon)
            positions.append(i // 3 + 1)
            # Use actual frequency if available, otherwise default
            freq = codon_freq_map.get(codon, 0.5)
            frequencies.append(freq)

    return positions, frequencies, codons


def calculate_sequence_statistics(sequence):
    """Calculate detailed statistics about a sequence."""
    sequence = sequence.upper()

    # Basic composition - handle both DNA (T) and RNA (U)
    nuc_counts = Counter(sequence)
    total = len(sequence)

    # Combine T and U counts (for RNA sequences)
    t_or_u_count = nuc_counts.get('T', 0) + nuc_counts.get('U', 0)
    a_count = nuc_counts.get('A', 0)
    g_count = nuc_counts.get('G', 0)
    c_count = nuc_counts.get('C', 0)

    stats = {
        'length': total,
        'gc_content': calculate_gc_content(sequence),
        'composition': {
            'A': a_count,
            'T': t_or_u_count,  # Combined T/U count
            'G': g_count,
            'C': c_count,
            'A_percent': (a_count / total * 100) if total > 0 else 0,
            'T_percent': (t_or_u_count / total * 100) if total > 0 else 0,
            'G_percent': (g_count / total * 100) if total > 0 else 0,
            'C_percent': (c_count / total * 100) if total > 0 else 0,
        },
        'dinucleotides': {},
        'gc_skew': 0,
        'at_skew': 0
    }

    # Calculate dinucleotide frequencies
    dinucs = {}
    for i in range(len(sequence) - 1):
        dinuc = sequence[i:i+2]
        dinucs[dinuc] = dinucs.get(dinuc, 0) + 1

    # Convert to percentages
    total_dinucs = sum(dinucs.values())
    if total_dinucs > 0:
        for dinuc, count in dinucs.items():
            stats['dinucleotides'][dinuc] = round(count / total_dinucs * 100, 2)

    # Calculate GC and AT skew
    if g_count + c_count > 0:
        stats['gc_skew'] = (g_count - c_count) / (g_count + c_count)
    if a_count + t_or_u_count > 0:
        stats['at_skew'] = (a_count - t_or_u_count) / (a_count + t_or_u_count)

    return stats


def calculate_all_candidates_composition(candidates, protein_length):
    """Calculate nucleotide composition for all candidate sequences."""
    compositions = []

    for i, candidate in enumerate(candidates):
        # Get CDS sequence only
        sequence = candidate['sequence'][:protein_length * 3].upper()
        nuc_counts = Counter(sequence)
        total = len(sequence)

        # Combine T and U counts
        t_or_u = nuc_counts.get('T', 0) + nuc_counts.get('U', 0)

        if total > 0:
            comp = {
                'sample': f'Sample {i+1}',
                'A': (nuc_counts.get('A', 0) / total * 100),
                'T/U': (t_or_u / total * 100),
                'G': (nuc_counts.get('G', 0) / total * 100),
                'C': (nuc_counts.get('C', 0) / total * 100)
            }
        else:
            comp = {'sample': f'Sample {i+1}', 'A': 0, 'T/U': 0, 'G': 0, 'C': 0}

        compositions.append(comp)

    return compositions


def calculate_codon_adaptation_heatmap(candidates, protein, codon_usage_file=None):
    """Calculate codon adaptation values for heatmap visualization of all candidates."""
    heatmap_data = []
    all_codons = []

    # TODO: Fix codon weight loading - currently returns 0.5 for all codons
    # The issue is that RNA sequences use U but codon usage tables might use T
    # Need to handle T/U conversion when looking up codon weights
    # Get codon weights if possible
    codon_weights = {}
    if codon_usage_file:
        try:
            from ..codon_usage import get_codon_usage
            cu = get_codon_usage(codon_usage_file)
            # Convert log weights to regular weights (0-1 scale)
            codon_weights = {codon: np.exp(log_w) for codon, log_w in cu.log_cai_w.items()}
        except Exception:
            # Fallback if codon usage loading fails
            pass

    # Process each candidate sequence
    for candidate in candidates:
        sequence = candidate['sequence'][:len(protein) * 3]  # Get CDS only
        codons = []
        adaptations = []

        for i in range(0, min(len(sequence), len(protein) * 3), 3):
            if i + 3 <= len(sequence):
                codon = sequence[i:i+3].upper()
                codons.append(codon)

                # Use actual codon weight if available
                if codon in codon_weights:
                    weight = codon_weights[codon]
                else:
                    # Fallback: use a middle value if codon not found
                    weight = 0.5

                adaptations.append(weight)

        # Store codons from first candidate for reference
        if not all_codons:
            all_codons = codons

        # Pad with NaN if needed to ensure all rows have same length
        max_length = len(protein)
        while len(adaptations) < max_length:
            adaptations.append(float('nan'))

        heatmap_data.append(adaptations[:max_length])

    return {
        'data': heatmap_data,
        'codons': all_codons,
        'num_candidates': len(candidates),
        'sequence_length': len(protein)
    }


def calculate_initial_metrics(protein, codon_usage_file):
    """Calculate metrics for the initial (most common codon) sequence."""
    from ..codon_usage import reverse_translate_most_common, get_codon_usage
    try:
        from ViennaRNA import fold
    except ImportError:
        # Fallback if ViennaRNA is not available
        def fold(seq):
            return '.' * len(seq), 0.0

    # Generate initial sequence using most common codons
    initial_seq = reverse_translate_most_common(protein, codon_usage_file)

    # Calculate folding
    structure, mfe = fold(initial_seq)

    # Calculate CAI using the codon usage table
    try:
        cu = get_codon_usage(codon_usage_file)
        cai = cu.calc_cai(initial_seq)
    except Exception:
        # Fallback if CAI calculation fails
        cai = 1.0  # Most common codons should have high CAI

    # Calculate GC content
    gc_content = calculate_gc_content(initial_seq)

    return {
        'sequence': initial_seq,
        'structure': structure,
        'mfe': mfe,
        'cai': cai,
        'gc_content': gc_content
    }


def calculate_rscu_values(sequence, protein, codon_usage_file=None):
    """Analyze codon usage in optimized sequence using genome-wide frequencies.

    Returns information about rare codon usage based on the codon usage file.
    """
    from collections import defaultdict

    # Get genome-wide codon frequencies from the codon usage file
    codon_frequencies = {}
    rscu_genome = {}

    if codon_usage_file:
        try:
            from ..codon_usage import get_codon_usage
            cu = get_codon_usage(codon_usage_file)

            # Get the frequency table
            for idx, row in cu.codon_table.iterrows():
                codon = row['codon'].replace('T', 'U')  # Convert to RNA
                aa = row['aa']
                freq = row['freq']
                codon_frequencies[codon] = freq

            # Calculate genome-wide RSCU for each codon
            # Group by amino acid to get synonymous codons
            aa_groups = cu.codon_table.groupby('aa')
            for aa, group in aa_groups:
                codons = group['codon'].values
                freqs = group['freq'].values

                # Calculate expected frequency under equal usage
                n_codons = len(codons)
                total_freq = freqs.sum()
                expected_freq = total_freq / n_codons

                # Calculate RSCU for each codon
                for codon, freq in zip(codons, freqs):
                    codon_rna = codon.replace('T', 'U')
                    if expected_freq > 0:
                        rscu_genome[codon_rna] = freq / expected_freq
                    else:
                        rscu_genome[codon_rna] = 0

        except Exception:
            # If loading fails, return empty results
            pass

    # Convert sequence to RNA
    sequence = sequence.upper().replace('T', 'U')

    # Count codons in our optimized sequence
    codon_counts = defaultdict(int)
    codon_positions = defaultdict(list)  # Track positions of each codon

    for i in range(0, min(len(sequence), len(protein) * 3), 3):
        if i + 3 <= len(sequence):
            codon = sequence[i:i+3]
            codon_counts[codon] += 1
            codon_positions[codon].append(i // 3 + 1)  # 1-based position

    # Return both genome-wide RSCU and our sequence's codon usage
    # This allows visualization of rare codon usage
    return rscu_genome, codon_counts


def check_restriction_sites(sequence, sites_to_check=None):
    """Check for restriction enzyme sites in sequence."""
    if sites_to_check is None:
        # Default common restriction sites
        sites_to_check = {
            'EcoRI': 'GAATTC',
            'BamHI': 'GGATCC',
            'HindIII': 'AAGCTT',
            'PstI': 'CTGCAG',
            'XbaI': 'TCTAGA',
            'SalI': 'GTCGAC',
            'NotI': 'GCGGCCGC',
            'XhoI': 'CTCGAG',
            'SacI': 'GAGCTC',
            'KpnI': 'GGTACC',
            'EarI (fwd)': 'GAAGAG',
            'EarI (rev)': 'CTCTTC'
        }

    results = []
    sequence = sequence.upper().replace('U', 'T')  # Convert to DNA

    for enzyme, site in sites_to_check.items():
        positions = []
        start = 0
        while True:
            pos = sequence.find(site, start)
            if pos == -1:
                break
            positions.append(pos + 1)  # 1-based position
            start = pos + 1

        results.append({
            'enzyme': enzyme,
            'site': site,
            'found': len(positions) > 0,
            'positions': positions
        })

    return results


def analyze_sequence_features(sequence, protein):
    """Analyze various sequence features for quality assessment."""
    features = {}

    # Convert to DNA for analysis
    dna_seq = sequence.upper().replace('U', 'T')

    # Start codon context (Kozak sequence for eukaryotes)
    # Ideal Kozak: gccRccATGG (R = purine A or G)
    if len(dna_seq) >= 3:
        start_codon = dna_seq[:3]
        features['start_codon'] = start_codon
        features['start_codon_valid'] = start_codon == 'ATG'

        # Check upstream context if available
        if len(protein) > 0:
            # For now, just note if it's ATG
            features['kozak_context'] = 'Standard ATG start'

    # Stop codon analysis
    # If protein includes stop codon (*), exclude it from the length calculation
    protein_no_stop = protein.rstrip('*')
    protein_end = len(protein_no_stop) * 3

    # Check if there's a stop codon in the sequence
    if len(dna_seq) >= protein_end + 3:
        stop_codon = dna_seq[protein_end:protein_end + 3]
    elif len(dna_seq) == len(protein) * 3 and protein.endswith('*'):
        # Stop codon is included in the CDS length (when protein has *)
        stop_codon = dna_seq[-3:]
    else:
        stop_codon = 'Not found'

    features['stop_codon'] = stop_codon
    features['stop_codon_valid'] = stop_codon in ['TAA', 'TAG', 'TGA']

    # Check for internal stop codons (excluding the intended stop codon)
    internal_stops = []
    for i in range(0, min(len(dna_seq), protein_end), 3):
        if i + 3 <= len(dna_seq):
            codon = dna_seq[i:i+3]
            if codon in ['TAA', 'TAG', 'TGA']:
                internal_stops.append((i // 3 + 1, codon))

    features['internal_stops'] = internal_stops
    features['has_internal_stops'] = len(internal_stops) > 0

    # Rare codon analysis
    rare_positions = find_rare_codons(sequence, protein, threshold=0.1)
    features['rare_codons'] = rare_positions
    features['rare_codon_count'] = len(rare_positions)
    features['rare_codon_percentage'] = (len(rare_positions) / len(protein) * 100) if protein else 0

    return features


def find_rare_codons(sequence, protein, threshold=0.1):
    """Find positions of rare codons based on frequency threshold."""
    # This is a simplified version - ideally would use organism-specific codon tables
    rare_positions = []

    # Common rare codons (example for E. coli)
    rare_codons = {
        'CGA', 'CGG', 'AGA', 'AGG',  # Rare arginine codons
        'CUA',  # Rare leucine
        'AUA',  # Rare isoleucine
        'CCC',  # Rare proline
    }

    sequence = sequence.upper().replace('U', 'T')

    for i in range(0, min(len(sequence), len(protein) * 3), 3):
        if i + 3 <= len(sequence):
            codon = sequence[i:i+3]
            if codon in rare_codons:
                rare_positions.append({
                    'position': i // 3 + 1,
                    'codon': codon,
                    'amino_acid': protein[i // 3] if i // 3 < len(protein) else ''
                })

    return rare_positions