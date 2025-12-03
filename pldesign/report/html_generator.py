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

"""HTML template generation for reports."""

from .metrics import calculate_gc_content
from .styles import get_css_styles
from .javascript import get_javascript_code


def generate_html_template(data):
    """Generate the HTML template with embedded data."""

    # Check if results exist
    if 'results' not in data:
        # Return a minimal error page
        return '''<!DOCTYPE html>
<html>
<head>
    <title>ParalinearDesign - No Results</title>
    <meta charset="utf-8">
</head>
<body>
    <h1>No optimization results available</h1>
    <p>The optimization did not produce any results to display.</p>
</body>
</html>'''

    # Format the primary result for display
    primary = data['results']['primary']
    initial = data['results']['initial']

    # Calculate changes
    mfe_change = primary['mfe'] - initial['mfe']
    cai_change = primary['cai'] - initial['cai']
    gc_change = primary['gc_content'] - initial['gc_content']

    # Prepare sequence name - use FASTA ID if available
    if data['metadata'].get('sequence_id'):
        seq_name = data['metadata']['sequence_id']
        page_title = f"{data['metadata']['sequence_id']} - ParalinearDesign Result"
    else:
        seq_name = f"Optimized sequence (Sample 1 of {data['task_info']['num_candidates']})"
        page_title = "ParalinearDesign Result"

    # Generate candidates section if multiple samples
    candidates_section = generate_candidates_section(data)

    # Generate advanced analysis sections
    codon_analysis_section = generate_codon_analysis_section(data)
    restriction_section = generate_restriction_sites_section(data)
    features_section = generate_sequence_features_section(data)

    # Get CSS and JavaScript
    css_styles = get_css_styles()
    js_code = get_javascript_code(data, seq_name, primary)

    html = f'''<!DOCTYPE html>
<html>
<head>
    <title>{page_title}</title>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <script src="https://cdn.plot.ly/plotly-2.27.0.min.js"></script>
    <style>{css_styles}</style>
</head>
<body>
    {generate_header(seq_name, primary)}

    <main class="main-content">
        {generate_task_info_section(data)}
        {generate_optimized_sequence_section(data, primary, initial, mfe_change, cai_change, gc_change)}
        {codon_analysis_section}
        {restriction_section}
        {features_section}
        {candidates_section}
        {generate_statistics_section(data)}
    </main>

    {generate_footer(data)}

    <script>{js_code}</script>
</body>
</html>'''

    return html


def generate_header(seq_name, primary):
    """Generate the page header."""
    return f'''
    <header class="page-header">
        <h1 class="project-name">ParalinearDesign Optimization Result</h1>
        <p class="project-tagline">
            {seq_name}
            <br>
            <span class="metrics-highlight">MFE: {primary['mfe']:.1f} kcal/mol</span>
            <span class="metrics-highlight">CAI: {primary['cai']:.3f}</span>
        </p>

        <div class="btn-group">
            <a href="#" class="btn" onclick="downloadSequence(); return false;">📄 Download FASTA</a>
            <a href="#" class="btn" onclick="downloadGenBank(); return false;">🧬 Download GenBank</a>
            <a href="#" class="btn" onclick="downloadResults(); return false;">📊 Download CSV</a>
            <a href="#" class="btn" onclick="downloadJSON(); return false;">📋 Download JSON</a>
            <a href="#" class="btn" onclick="window.print(); return false;">🖨️ Print Report</a>
        </div>
    </header>'''


def generate_task_info_section(data):
    """Generate task information section."""
    return f'''
        <section id="task-info">
            <h1>Task Information</h1>

            <h2>Run Details</h2>
            <table>
                <tr>
                    <th>Protein Length</th>
                    <td>{data['task_info']['protein_length']} amino acids</td>
                    <th>3' UTR Length</th>
                    <td>{data['task_info']['utr3_length']} nucleotides</td>
                </tr>
                <tr>
                    <th>Number of Candidates</th>
                    <td>{data['task_info']['num_candidates']}</td>
                    <th>Duration</th>
                    <td>{data['task_info']['duration']}</td>
                </tr>
                <tr>
                    <th>Start Time</th>
                    <td class="local-time" data-iso="{data['task_info'].get('start_time_iso', '')}">{data['task_info']['start_time']}</td>
                    <th>End Time</th>
                    <td class="local-time" data-iso="{data['task_info'].get('end_time_iso', '')}">{data['task_info']['end_time']}</td>
                </tr>
            </table>

            <h2>Optimization Settings</h2>
            <table>
                <tr>
                    <th>Lambda (λ)</th>
                    <td>{data['parameters']['lambda']}</td>
                    <th>Gamma (γ)</th>
                    <td>{data['parameters']['gamma']}</td>
                </tr>
                <tr>
                    <th>Minimum CAI Weight</th>
                    <td>{data['parameters']['minimum_cai_weight']}</td>
                    <th>Minimum RSCU</th>
                    <td>{data['parameters']['minimum_rscu']}</td>
                </tr>
                <tr>
                    <th>Number of Samples</th>
                    <td>{data['parameters']['num_random_samples']}</td>
                    <th>Random Seed Start</th>
                    <td>{data['parameters']['random_seed_start']}</td>
                </tr>
                <tr>
                    <th>Threads</th>
                    <td>{data['parameters']['threads']}</td>
                    <th>Exclude Start</th>
                    <td>{data['parameters'].get('exclude_start', 0)} aa</td>
                </tr>
                <tr>
                    <th>Codon Usage File</th>
                    <td colspan="3">{data['parameters']['codon_usage_file']}</td>
                </tr>
            </table>

            <h2>Command Line</h2>
            <div class="sequence-display">{data['metadata']['command']}</div>
        </section>'''


def generate_optimized_sequence_section(data, primary, initial, mfe_change, cai_change, gc_change):
    """Generate optimized sequence section."""
    return f'''
        <section id="optimized-sequence">
            <h1>Optimized Sequence</h1>

            <h2>Sequence Metrics Comparison</h2>
            <p style="font-size: 0.9em; color: #666; margin-bottom: 1rem;">
                <em>Note: The initial sequence is generated using the most frequent codons from the codon usage table,
                as the input is provided as a protein sequence.</em>
            </p>
            <table>
                <thead>
                    <tr>
                        <th>Metric</th>
                        <th>Initial</th>
                        <th>Optimized</th>
                        <th>Change</th>
                    </tr>
                </thead>
                <tbody>
                    <tr>
                        <td><strong>MFE (kcal/mol)</strong></td>
                        <td>{initial['mfe']:.2f}</td>
                        <td>{primary['mfe']:.2f}</td>
                        <td class="{'positive' if mfe_change < 0 else 'negative'}">{mfe_change:+.2f}</td>
                    </tr>
                    <tr>
                        <td><strong>CAI</strong></td>
                        <td>{initial['cai']:.3f}</td>
                        <td>{primary['cai']:.3f}</td>
                        <td class="{'positive' if cai_change > 0 else 'negative'}">{cai_change:+.3f}</td>
                    </tr>
                    <tr>
                        <td><strong>GC Content (%)</strong></td>
                        <td>{initial['gc_content']:.1f}</td>
                        <td>{primary['gc_content']:.1f}</td>
                        <td>{gc_change:+.1f}</td>
                    </tr>
                </tbody>
            </table>

            <h2>Optimized Sequence</h2>
            <div class="sequence-display">{primary['sequence']}</div>

            <h2>Predicted Secondary Structure</h2>
            <div class="structure-display">{primary['structure']}</div>
            <p><strong>Minimum Free Energy:</strong> {primary['mfe']:.2f} kcal/mol</p>

            <h2>Local GC Content</h2>
            <div id="local-metrics-plot"></div>

            <h2>Secondary Structure Visualization</h2>
            <div class="structure-viz-controls">
                <select id="forna-server-select">
                    <option value="">Select visualization server...</option>
                    <option value="https://pub-forna.qbio.io/">Seoul National University</option>
                    <option value="http://rna.tbi.univie.ac.at/forna/forna.html">University of Vienna</option>
                </select>
                <button id="show-forna-btn" class="btn-inline" disabled>Show</button>
            </div>
            <div id="forna-container" style="display: none;">
                <iframe id="forna-iframe" width="100%" height="600px" frameBorder="0" style="border-radius: 8px; margin-top: 1rem;"></iframe>
            </div>
        </section>'''


def generate_candidates_section(data):
    """Generate candidates section for multiple samples."""
    candidates_section = ''
    if len(data['results']['candidates']) > 1:
        candidates_rows = ''
        for i, candidate in enumerate(data['results']['candidates']):
            gc = calculate_gc_content(candidate['sequence'][:data['task_info']['protein_length']*3])
            candidates_rows += f'''
                <tr data-sample="{i+1}" data-mfe="{candidate['mfe']}" data-cai="{candidate['cai']}" data-gc="{gc}">
                    <td>Sample {i+1}</td>
                    <td>{candidate['mfe']:.2f}</td>
                    <td>{candidate['cai']:.3f}</td>
                    <td>{gc:.1f}</td>
                </tr>'''

        candidates_section = f'''
        <section id="candidates">
            <h1>Multiple Candidates Analysis</h1>
            <div id="candidates-scatter"></div>
            <table id="candidates-table" class="sortable-table">
                <thead>
                    <tr>
                        <th class="sortable" data-sort="sample">ID <span class="sort-arrow"></span></th>
                        <th class="sortable" data-sort="mfe">MFE (kcal/mol) <span class="sort-arrow"></span></th>
                        <th class="sortable" data-sort="cai">CAI <span class="sort-arrow"></span></th>
                        <th class="sortable" data-sort="gc">GC Content (%) <span class="sort-arrow"></span></th>
                    </tr>
                </thead>
                <tbody>{candidates_rows}
                </tbody>
            </table>
        </section>'''

    return candidates_section


def generate_statistics_section(data):
    """Generate sequence statistics section."""
    if 'results' not in data or 'statistics' not in data['results']:
        return ''

    stats = data['results']['statistics']
    return f'''
        <section id="sequence-statistics">
            <h1>Sequence Statistics</h1>
            <div class="metrics-table">
                <div class="metric-card">
                    <div class="metric-label">Sequence Length</div>
                    <div class="metric-value">{stats['length']}</div>
                </div>
                <div class="metric-card">
                    <div class="metric-label">GC Content</div>
                    <div class="metric-value">{stats['gc_content']:.1f}%</div>
                </div>
                <div class="metric-card">
                    <div class="metric-label">GC Skew</div>
                    <div class="metric-value">{stats['gc_skew']:.3f}</div>
                </div>
                <div class="metric-card">
                    <div class="metric-label">AT Skew</div>
                    <div class="metric-value">{stats['at_skew']:.3f}</div>
                </div>
            </div>

            <h2>Nucleotide Composition</h2>
            <div id="nucleotide-pie-chart"></div>

            <h2>Codon Adaptation Weights</h2>
            <div id="codon-heatmap"></div>
        </section>'''


def generate_codon_analysis_section(data):
    """Generate codon usage analysis section."""
    if 'results' not in data or 'rscu_analysis' not in data['results']:
        return ''

    return '''
        <section id="codon-analysis" class="section">
            <h2>Rare Codon Analysis</h2>
            <div id="rscu-chart"></div>
            <h3>Codon Usage Summary</h3>
            <div class="codon-usage-legend">
                <span class="legend-item"><span class="codon-box very-rare"></span> RSCU &lt; 0.5 (Very Rare)</span>
                <span class="legend-item"><span class="codon-box rare"></span> RSCU &lt; 0.75 (Rare)</span>
                <span class="legend-item"><span class="codon-box uncommon"></span> RSCU &lt; 1.0 (Uncommon)</span>
                <span class="legend-item"><span class="codon-box common"></span> RSCU ≥ 1.0 (Common)</span>
            </div>
            <div id="codon-sequence-view"></div>
        </section>'''


def generate_restriction_sites_section(data):
    """Generate restriction sites analysis section."""
    if 'results' not in data or 'restriction_sites' not in data['results']:
        return ''

    return '''
        <section id="restriction-sites" class="section">
            <h2>Restriction Site Analysis</h2>
            <div id="restriction-sites-table"></div>
            <div id="restriction-map"></div>
        </section>'''


def generate_sequence_features_section(data):
    """Generate sequence features analysis section."""
    if 'results' not in data or 'sequence_features' not in data['results']:
        return ''

    features = data['results']['sequence_features']

    # Build features table HTML
    features_html = '<table class="features-table"><tbody>'

    if 'start_codon' in features:
        features_html += f'''
            <tr>
                <th>Start Codon</th>
                <td>{features['start_codon']} {'✓' if features['start_codon_valid'] else '✗'}</td>
            </tr>'''

    if 'stop_codon' in features:
        features_html += f'''
            <tr>
                <th>Stop Codon</th>
                <td>{features['stop_codon']}</td>
            </tr>'''

    if 'internal_stops' in features:
        status = '✗ Found' if features['has_internal_stops'] else '✓ None'
        features_html += f'''
            <tr>
                <th>Internal Stop Codons</th>
                <td>{status}</td>
            </tr>'''

    if 'rare_codon_count' in features:
        features_html += f'''
            <tr>
                <th>Rare Codons</th>
                <td>{features['rare_codon_count']} ({features['rare_codon_percentage']:.1f}% of sequence)</td>
            </tr>'''

    features_html += '</tbody></table>'

    return f'''
        <section id="sequence-features" class="section">
            <h2>Sequence Features</h2>
            {features_html}
        </section>'''


def generate_footer(data):
    """Generate page footer."""
    return f'''
    <footer class="footer">
        <p>Report generated by <a href="https://github.com/ChangLabSNU/ParalinearDesign">ParalinearDesign</a> v{data['metadata']['version']}</p>
        <p>Generated at <span class="local-time" data-iso="{data['metadata'].get('timestamp_iso', '')}">{data['metadata']['timestamp']}</span></p>
    </footer>'''