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

"""JavaScript code generation for HTML reports."""

import json


def get_javascript_code(data, seq_name, primary):
    """Generate JavaScript code for the report."""

    # Embed the data
    report_data_json = json.dumps(data, indent=2)
    primary_sequence = f">{seq_name}\\n{primary['sequence']}"

    return f'''
        // Embed data for download functions
        const reportData = {report_data_json};
        const primarySequence = `{primary_sequence}`;

        // Format times in local timezone
        function formatLocalTime(isoString) {{
            const date = new Date(isoString);
            return date.toLocaleString();
        }}

        // Create visualizations
        document.addEventListener('DOMContentLoaded', function() {{
            // Global config for all Plotly charts
            const config = {{
                responsive: true,
                displayModeBar: true,
                displaylogo: false,
                modeBarButtonsToRemove: ['pan2d', 'select2d', 'lasso2d', 'autoScale2d']
            }};

            // Update time displays to local timezone
            const timeElements = document.querySelectorAll('.local-time');
            timeElements.forEach(elem => {{
                const isoTime = elem.getAttribute('data-iso');
                if (isoTime) {{
                    elem.textContent = formatLocalTime(isoTime);
                }}
            }});

            {generate_gc_plot_code()}
            {generate_candidates_scatter_code()}
            {generate_nucleotide_pie_code()}
            {generate_heatmap_code()}
            {generate_rscu_analysis_code()}
            {generate_restriction_sites_code()}
            {generate_table_sorting_code()}
            {generate_forna_selector_code()}
        }});

        {generate_download_functions()}
    '''


def generate_gc_plot_code():
    """Generate GC content plot code."""
    return '''
            // Local metrics plot
            if (reportData.results && reportData.results.visualizations) {
                const viz = reportData.results.visualizations;

                // Optimize for large sequences
                const MAX_PLOT_POINTS = 2000;
                let positions = viz.gc_local.positions;
                let values = viz.gc_local.values;
                let initialPositions = viz.gc_local.initial_positions || positions;
                let initialValues = viz.gc_local.initial_values || [];

                if (positions.length > MAX_PLOT_POINTS) {
                    const step = Math.ceil(positions.length / MAX_PLOT_POINTS);
                    const downsampledPositions = [];
                    const downsampledValues = [];
                    const downsampledInitialValues = [];

                    for (let i = 0; i < positions.length; i += step) {
                        downsampledPositions.push(positions[i]);
                        downsampledValues.push(values[i]);
                        if (initialValues.length > i) {
                            downsampledInitialValues.push(initialValues[i]);
                        }
                    }

                    positions = downsampledPositions;
                    values = downsampledValues;
                    if (initialValues.length > 0) {
                        initialValues = downsampledInitialValues;
                    }
                }

                // Traces array to hold both lines
                const traces = [];

                // Initial sequence GC content trace (if available)
                if (initialValues && initialValues.length > 0) {
                    const initialGcTrace = {
                        x: initialPositions,
                        y: initialValues,
                        type: 'scatter',
                        mode: 'lines',
                        name: 'Initial (most frequent codons)',
                        line: {color: '#cccccc', width: 1.5},
                        opacity: 0.7,
                        yaxis: 'y'
                    };
                    traces.push(initialGcTrace);
                }

                // Optimized sequence GC content trace
                const gcTrace = {
                    x: positions,
                    y: values,
                    type: 'scatter',
                    mode: 'lines',
                    name: 'Optimized',
                    line: {color: '#2a5298', width: 2},
                    yaxis: 'y'
                };
                traces.push(gcTrace);

                // Layout for the plot
                const layout = {
                    title: 'Local GC Content (50nt window)',
                    xaxis: {
                        title: 'Position (nt)',
                        showgrid: true,
                        gridcolor: '#eee'
                    },
                    yaxis: {
                        title: 'GC Content (%)',
                        showgrid: true,
                        gridcolor: '#eee',
                        range: [0, 100]
                    },
                    height: 400,
                    margin: {t: 40, b: 60, l: 60, r: 40},
                    plot_bgcolor: '#fafafa',
                    paper_bgcolor: 'white',
                    font: {family: '-apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif'},
                    hovermode: 'x unified',
                    showlegend: true,
                    legend: {
                        x: 0.02,
                        y: 0.98,
                        bgcolor: 'rgba(255,255,255,0.8)',
                        bordercolor: '#ccc',
                        borderwidth: 1
                    }
                };

                Plotly.newPlot('local-metrics-plot', traces, layout, config);
            }'''


def generate_candidates_scatter_code():
    """Generate candidates scatter plot code."""
    return '''
            // Multiple candidates scatter plot
            if (reportData.results && reportData.results.candidates && reportData.results.candidates.length > 1) {
                const candidates = reportData.results.candidates;
                const scatterTrace = {
                    x: candidates.map(c => c.mfe),
                    y: candidates.map(c => c.cai),
                    mode: 'markers',
                    type: 'scatter',
                    marker: {
                        size: 12,
                        color: candidates.map((c, i) => i === 0 ? '#ff6b6b' : '#2a5298'),
                        line: {
                            color: 'white',
                            width: 2
                        }
                    },
                    text: candidates.map((c, i) => `Sample ${i+1}<br>MFE: ${c.mfe.toFixed(2)}<br>CAI: ${c.cai.toFixed(3)}`),
                    hovertemplate: '%{text}<extra></extra>'
                };

                const scatterLayout = {
                    title: 'MFE vs CAI Distribution',
                    xaxis: {
                        title: 'MFE (kcal/mol)',
                        showgrid: true,
                        gridcolor: '#eee'
                    },
                    yaxis: {
                        title: 'CAI',
                        showgrid: true,
                        gridcolor: '#eee'
                    },
                    height: 400,
                    margin: {t: 40, b: 60, l: 60, r: 60},
                    plot_bgcolor: '#fafafa',
                    paper_bgcolor: 'white',
                    font: {family: '-apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif'},
                    showlegend: false
                };

                Plotly.newPlot('candidates-scatter', [scatterTrace], scatterLayout, config);
            }'''


def generate_nucleotide_pie_code():
    """Generate nucleotide composition visualization code."""
    return '''
            // Nucleotide composition visualization
            if (reportData.results && reportData.results.visualizations && reportData.results.visualizations.compositions) {
                const compositions = reportData.results.visualizations.compositions;

                if (compositions.length === 1) {
                    // Single sample - use pie chart
                    const comp = compositions[0];
                    const pieData = [{
                        values: [comp.A, comp.C, comp.G, comp['T/U']],
                        labels: ['A', 'C', 'G', 'U'],
                        type: 'pie',
                        marker: {
                            colors: ['#228be6', '#40c057', '#f08c00', '#e03131']
                        },
                        textinfo: 'label+percent',
                        textposition: 'outside',
                        hovertemplate: '%{label}: %{value:.1f}%<extra></extra>'
                    }];

                    const pieLayout = {
                        title: 'Nucleotide Distribution',
                        height: 400,
                        margin: {t: 60, b: 40, l: 40, r: 40},
                        font: {family: '-apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif'}
                    };

                    Plotly.newPlot('nucleotide-pie-chart', pieData, pieLayout, config);
                } else {
                    // Multiple samples - use horizontal stacked bar chart
                    const samples = compositions.map(c => c.sample);

                    const traces = [
                        {
                            name: 'A',
                            type: 'bar',
                            orientation: 'h',
                            y: samples,
                            x: compositions.map(c => c.A),
                            marker: {color: '#228be6'},
                            hovertemplate: 'A: %{x:.1f}%<extra></extra>'
                        },
                        {
                            name: 'C',
                            type: 'bar',
                            orientation: 'h',
                            y: samples,
                            x: compositions.map(c => c.C),
                            marker: {color: '#40c057'},
                            hovertemplate: 'C: %{x:.1f}%<extra></extra>'
                        },
                        {
                            name: 'G',
                            type: 'bar',
                            orientation: 'h',
                            y: samples,
                            x: compositions.map(c => c.G),
                            marker: {color: '#f08c00'},
                            hovertemplate: 'G: %{x:.1f}%<extra></extra>'
                        },
                        {
                            name: 'U',
                            type: 'bar',
                            orientation: 'h',
                            y: samples,
                            x: compositions.map(c => c['T/U']),
                            marker: {color: '#e03131'},
                            hovertemplate: 'U: %{x:.1f}%<extra></extra>'
                        }
                    ];

                    const barLayout = {
                        title: 'Nucleotide Distribution by Sample',
                        barmode: 'stack',
                        height: Math.max(300, 100 + compositions.length * 40),
                        xaxis: {
                            title: 'Percentage (%)',
                            range: [0, 100]
                        },
                        yaxis: {
                            title: '',
                            autorange: 'reversed'
                        },
                        margin: {t: 60, b: 60, l: 80, r: 40},
                        font: {family: '-apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif'},
                        showlegend: true,
                        legend: {
                            orientation: 'h',
                            y: 1.1,
                            x: 0.5,
                            xanchor: 'center'
                        }
                    };

                    Plotly.newPlot('nucleotide-pie-chart', traces, barLayout, config);
                }
            }'''


def generate_heatmap_code():
    """Generate codon adaptation heatmap code."""
    return '''
            // Codon adaptation heatmap
            if (reportData.results && reportData.results.visualizations && reportData.results.visualizations.heatmap) {
                const heatmap = reportData.results.visualizations.heatmap;

                // Optimize for large datasets
                const MAX_HEATMAP_POINTS = 5000;
                const totalPoints = heatmap.data.length * (heatmap.data[0] ? heatmap.data[0].length : 0);
                let downsampleFactor = 1;

                if (totalPoints > MAX_HEATMAP_POINTS && heatmap.data[0]) {
                    downsampleFactor = Math.ceil(heatmap.data[0].length / (MAX_HEATMAP_POINTS / heatmap.data.length));
                }

                // Create y-axis labels for samples
                const yLabels = [];
                for (let i = 0; i < heatmap.num_candidates; i++) {
                    yLabels.push(`Sample ${i + 1}`);
                }

                // Downsample data if needed
                let processedData = heatmap.data;
                let processedCodons = heatmap.codons;

                if (downsampleFactor > 1) {
                    processedData = heatmap.data.map(row => {
                        const downsampled = [];
                        for (let j = 0; j < row.length; j += downsampleFactor) {
                            downsampled.push(row[j]);
                        }
                        return downsampled;
                    });

                    processedCodons = [];
                    for (let j = 0; j < heatmap.codons.length; j += downsampleFactor) {
                        processedCodons.push(heatmap.codons[j]);
                    }
                }

                // Create custom hover text with codon information
                const hoverText = [];
                for (let i = 0; i < processedData.length; i++) {
                    const row = [];
                    for (let j = 0; j < processedData[i].length; j++) {
                        const codon = processedCodons[j] || '';
                        const weight = processedData[i][j];
                        if (!isNaN(weight)) {
                            row.push(`Pos ${j * downsampleFactor + 1}: ${codon}<br>Weight: ${weight.toFixed(3)}`);
                        } else {
                            row.push('');
                        }
                    }
                    hoverText.push(row);
                }

                const heatmapTrace = {
                    z: processedData,
                    type: 'heatmap',
                    colorscale: 'RdYlGn',
                    reversescale: false,
                    showscale: true,
                    y: yLabels,
                    text: hoverText,
                    hovertemplate: '%{text}<br>Sample: %{y}<extra></extra>',
                    colorbar: {
                        title: 'Weight',
                        titleside: 'right',
                        thickness: 15,
                        len: 0.5
                    }
                };

                const heatmapLayout = {
                    title: 'Codon Adaptation Weights by Position (All Samples)',
                    xaxis: {
                        title: 'Codon Position',
                        showgrid: false,
                        dtick: Math.ceil(heatmap.sequence_length / 20)  // Show every Nth tick for readability
                    },
                    yaxis: {
                        title: 'Sample',
                        showgrid: false,
                        autorange: 'reversed'
                    },
                    height: Math.max(300, 50 + heatmap.num_candidates * 20),  // Dynamic height based on number of samples
                    margin: {t: 60, b: 60, l: 80, r: 100},
                    paper_bgcolor: 'white',
                    font: {family: '-apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif'}
                };

                Plotly.newPlot('codon-heatmap', [heatmapTrace], heatmapLayout, config);
            }'''


def generate_download_functions():
    """Generate download functions."""
    return '''
        function downloadSequence() {
            const blob = new Blob([primarySequence], {type: 'text/plain'});
            const url = URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = 'optimized_sequence.fasta';
            a.click();
            URL.revokeObjectURL(url);
        }

        function downloadResults() {
            const csv = 'sequence,structure,mfe,cai\\n' +
                reportData.results.candidates.map(r =>
                    `"${r.sequence}","${r.structure}","${r.mfe}","${r.cai}"`
                ).join('\\n');
            const blob = new Blob([csv], {type: 'text/csv'});
            const url = URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = 'results.csv';
            a.click();
            URL.revokeObjectURL(url);
        }

        function downloadParameters() {
            const blob = new Blob([JSON.stringify(reportData.parameters, null, 2)], {type: 'application/json'});
            const url = URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = 'parameters.json';
            a.click();
            URL.revokeObjectURL(url);
        }

        function downloadGenBank() {
            // Generate GenBank format
            const protein = reportData.results.protein || '';
            const sequence = reportData.results.primary.sequence;
            const date = new Date();
            const dateStr = date.toISOString().split('T')[0].replace(/-/g, '');
            const gbDate = date.toLocaleDateString('en-US', { day: '2-digit', month: 'short', year: 'numeric' }).toUpperCase().replace(/ /g, '-');

            let genbank = [];
            genbank.push(`LOCUS       PLDesign_${dateStr}    ${sequence.length} bp    mRNA    linear   SYN ${gbDate}`);
            genbank.push('DEFINITION  Optimized mRNA sequence by ParalinearDesign');
            genbank.push('ACCESSION   .');
            genbank.push('VERSION     .');
            genbank.push('KEYWORDS    .');
            genbank.push('SOURCE      synthetic construct');
            genbank.push('  ORGANISM  synthetic construct');
            genbank.push('FEATURES             Location/Qualifiers');
            if (protein) {
                genbank.push(`     CDS             1..${protein.length * 3}`);
                genbank.push('                     /product="optimized protein"');
                genbank.push(`                     /translation="${protein}"`);
                if (sequence.length > protein.length * 3) {
                    genbank.push(`     3'UTR           ${protein.length * 3 + 1}..${sequence.length}`);
                }
            }
            genbank.push('ORIGIN');

            // Format sequence
            for (let i = 0; i < sequence.length; i += 60) {
                const lineNum = String(i + 1).padStart(9, ' ');
                const seqLine = sequence.slice(i, i + 60).toLowerCase();
                let formatted = '';
                for (let j = 0; j < seqLine.length; j += 10) {
                    formatted += seqLine.slice(j, j + 10) + ' ';
                }
                genbank.push(`${lineNum} ${formatted.trim()}`);
            }
            genbank.push('//');

            const blob = new Blob([genbank.join('\\n')], {type: 'text/plain'});
            const url = URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = 'optimized_sequence.gb';
            a.click();
            URL.revokeObjectURL(url);
        }

        function downloadJSON() {
            const exportData = {
                metadata: reportData.metadata,
                parameters: reportData.parameters,
                results: {
                    primary: reportData.results.primary,
                    statistics: reportData.results.statistics,
                    candidates: reportData.results.candidates || []
                }
            };

            const blob = new Blob([JSON.stringify(exportData, null, 2)], {type: 'application/json'});
            const url = URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = 'pldesign_results.json';
            a.click();
            URL.revokeObjectURL(url);
        }'''


def generate_rscu_analysis_code():
    """Generate rare codon usage visualization code."""
    return '''
            // Rare codon usage visualization
            if (reportData.results && reportData.results.rscu_analysis) {
                const rscu = reportData.results.rscu_analysis;

                // Filter to show only codons that appear in our sequence
                const usedCodons = [];
                const rscuValues = [];
                const counts = [];
                const colors = [];

                // Sort codons by RSCU value (genome-wide)
                const sortedCodons = Object.keys(rscu.codon_counts)
                    .filter(codon => rscu.codon_counts[codon] > 0)
                    .sort((a, b) => (rscu.rscu_values[a] || 0) - (rscu.rscu_values[b] || 0));

                sortedCodons.forEach(codon => {
                    const rscuVal = rscu.rscu_values[codon] || 0;
                    const count = rscu.codon_counts[codon];

                    usedCodons.push(codon);
                    rscuValues.push(rscuVal);
                    counts.push(count);

                    // Color based on RSCU: red for rare (RSCU < 0.5), yellow for medium, green for preferred
                    if (rscuVal < 0.5) {
                        colors.push('#ff4444');  // Rare codon
                    } else if (rscuVal < 1.0) {
                        colors.push('#ffaa44');  // Below average
                    } else if (rscuVal < 1.5) {
                        colors.push('#44aaff');  // Average to above average
                    } else {
                        colors.push('#44ff44');  // Preferred codon
                    }
                });

                // Create bar chart for codons used in our sequence
                const rscuTrace = {
                    x: usedCodons,
                    y: rscuValues,
                    type: 'bar',
                    marker: {
                        color: colors
                    },
                    text: counts.map((c, i) => `Count: ${c}<br>RSCU: ${rscuValues[i].toFixed(2)}`),
                    textposition: 'none',
                    hovertemplate: 'Codon: %{x}<br>Genome RSCU: %{y:.2f}<br>%{text}<extra></extra>'
                };

                const rscuLayout = {
                    title: 'Codon Usage in Optimized Sequence (Genome-wide RSCU)',
                    xaxis: {
                        title: 'Codon',
                        tickangle: -45,
                        showgrid: false
                    },
                    yaxis: {
                        title: 'Genome-wide RSCU Value',
                        showgrid: true,
                        gridcolor: '#eee',
                        range: [0, Math.max(...rscuValues) * 1.2]
                    },
                    height: 400,
                    margin: {t: 60, b: 100, l: 60, r: 40},
                    paper_bgcolor: 'white',
                    plot_bgcolor: '#fafafa',
                    font: {family: '-apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif'},
                    shapes: [{
                        type: 'line',
                        x0: 0,
                        x1: 1,
                        xref: 'paper',
                        y0: 1,
                        y1: 1,
                        line: {
                            color: 'rgba(0,0,0,0.3)',
                            width: 1,
                            dash: 'dash'
                        }
                    }, {
                        type: 'line',
                        x0: 0,
                        x1: 1,
                        xref: 'paper',
                        y0: 0.5,
                        y1: 0.5,
                        line: {
                            color: 'rgba(255,0,0,0.3)',
                            width: 1,
                            dash: 'dash'
                        }
                    }],
                    annotations: [{
                        text: 'RSCU = 1 (expected under equal usage)',
                        x: 0.98,
                        xref: 'paper',
                        y: 1,
                        yref: 'y',
                        showarrow: false,
                        xanchor: 'right',
                        yanchor: 'bottom',
                        font: {size: 10, color: 'rgba(0,0,0,0.5)'}
                    }, {
                        text: 'RSCU < 0.5 (rare codons)',
                        x: 0.98,
                        xref: 'paper',
                        y: 0.5,
                        yref: 'y',
                        showarrow: false,
                        xanchor: 'right',
                        yanchor: 'bottom',
                        font: {size: 10, color: 'rgba(255,0,0,0.5)'}
                    }]
                };

                Plotly.newPlot('rscu-chart', [rscuTrace], rscuLayout, config);

                // Codon sequence view
                if (rscu.rscu_values && reportData.results && reportData.results.primary_sequence) {
                    const seqDiv = document.getElementById('codon-sequence-view');
                    if (seqDiv) {
                        const sequence = reportData.results.primary_sequence.sequence;
                        const protein = reportData.results.primary_sequence.protein;
                        const geneticCode = {
                            'UUU':'F', 'UUC':'F', 'UUA':'L', 'UUG':'L',
                            'UCU':'S', 'UCC':'S', 'UCA':'S', 'UCG':'S',
                            'UAU':'Y', 'UAC':'Y', 'UGU':'C', 'UGC':'C',
                            'UGG':'W', 'CUU':'L', 'CUC':'L', 'CUA':'L',
                            'CUG':'L', 'CCU':'P', 'CCC':'P', 'CCA':'P',
                            'CCG':'P', 'CAU':'H', 'CAC':'H', 'CAA':'Q',
                            'CAG':'Q', 'CGU':'R', 'CGC':'R', 'CGA':'R',
                            'CGG':'R', 'AUU':'I', 'AUC':'I', 'AUA':'I',
                            'AUG':'M', 'ACU':'T', 'ACC':'T', 'ACA':'T',
                            'ACG':'T', 'AAU':'N', 'AAC':'N', 'AAA':'K',
                            'AAG':'K', 'AGU':'S', 'AGC':'S', 'AGA':'R',
                            'AGG':'R', 'GUU':'V', 'GUC':'V', 'GUA':'V',
                            'GUG':'V', 'GCU':'A', 'GCC':'A', 'GCA':'A',
                            'GCG':'A', 'GAU':'D', 'GAC':'D', 'GAA':'E',
                            'GAG':'E', 'GGU':'G', 'GGC':'G', 'GGA':'G',
                            'GGG':'G', 'UAA':'*', 'UAG':'*', 'UGA':'*'
                        };

                        // Convert to RNA and work with CDS only
                        const rnaSeq = sequence.replace(/T/g, 'U').substring(0, protein.length * 3);
                        const codonsPerLine = 20;  // Number of codons per line
                        let html = '';

                        for (let lineStart = 0; lineStart < rnaSeq.length; lineStart += codonsPerLine * 3) {
                            const lineEnd = Math.min(lineStart + codonsPerLine * 3, rnaSeq.length);
                            const lineSeq = rnaSeq.substring(lineStart, lineEnd);

                            // Generate amino acid line
                            let aaLine = '';
                            let rnaLine = '';

                            for (let i = 0; i < lineSeq.length; i += 3) {
                                const codon = lineSeq.substring(i, i + 3);
                                if (codon.length === 3) {
                                    const aa = geneticCode[codon] || '?';
                                    // Center the amino acid over the codon (codon is 3 chars + 1 space = 4 chars total)
                                    aaLine += ' ' + aa + '  ';

                                    // Get RSCU value and determine class
                                    const rscuVal = rscu.rscu_values[codon] || 0;
                                    let codonClass = '';
                                    if (rscuVal < 0.5) {
                                        codonClass = 'very-rare';
                                    } else if (rscuVal < 0.75) {
                                        codonClass = 'rare';
                                    } else if (rscuVal < 1.0) {
                                        codonClass = 'uncommon';
                                    }

                                    // Add codon with appropriate styling - all codons use span for consistent width
                                    rnaLine += `<span class="codon ${codonClass}">${codon}</span>`;
                                }
                            }

                            // Create the line HTML
                            const position = lineStart / 3 + 1;
                            html += `<div class="codon-line">`;
                            html += `<div><span class="position-label">${position}:</span>`;
                            html += `<span class="amino-acid-line">${aaLine}</span></div>`;
                            html += `<div><span class="position-label"></span>`;
                            html += `<span class="rna-sequence-line">${rnaLine}</span></div>`;
                            html += `</div>`;
                        }

                        seqDiv.innerHTML = html;
                    }
                }
            }'''


def generate_restriction_sites_code():
    """Generate restriction sites visualization code."""
    return '''
            // Restriction sites analysis
            if (reportData.results && reportData.results.restriction_sites) {
                const sites = reportData.results.restriction_sites;
                const tableDiv = document.getElementById('restriction-sites-table');

                if (tableDiv) {
                    let tableHTML = '<table class="restriction-table"><thead><tr>';
                    tableHTML += '<th>Enzyme</th><th>Recognition Site</th><th>Status</th><th>Positions</th>';
                    tableHTML += '</tr></thead><tbody>';

                    sites.forEach(site => {
                        const statusClass = site.found ? 'found' : 'not-found';
                        const statusText = site.found ? '✓ Found' : '✗ Not Found';
                        const positions = site.positions.length > 0 ? site.positions.join(', ') : '-';

                        tableHTML += '<tr>';
                        tableHTML += `<td><strong>${site.enzyme}</strong></td>`;
                        tableHTML += `<td><code>${site.site}</code></td>`;
                        tableHTML += `<td class="${statusClass}">${statusText}</td>`;
                        tableHTML += `<td>${positions}</td>`;
                        tableHTML += '</tr>';
                    });

                    tableHTML += '</tbody></table>';
                    tableDiv.innerHTML = tableHTML;
                }

                // Create position map visualization if sites found
                const foundSites = sites.filter(s => s.found);
                if (foundSites.length > 0 && document.getElementById('restriction-map')) {
                    const seqLength = reportData.results.primary.sequence.length;

                    // Create scatter plot showing restriction site positions
                    const traces = foundSites.map((site, idx) => ({
                        x: site.positions,
                        y: Array(site.positions.length).fill(idx),
                        mode: 'markers',
                        type: 'scatter',
                        name: site.enzyme,
                        marker: {
                            size: 10,
                            symbol: 'diamond'
                        },
                        hovertemplate: `${site.enzyme}<br>Position: %{x}<extra></extra>`
                    }));

                    const mapLayout = {
                        title: 'Restriction Site Map',
                        xaxis: {
                            title: 'Position (bp)',
                            range: [0, seqLength],
                            showgrid: true,
                            gridcolor: '#eee'
                        },
                        yaxis: {
                            title: 'Enzyme',
                            tickmode: 'array',
                            tickvals: foundSites.map((s, i) => i),
                            ticktext: foundSites.map(s => s.enzyme),
                            showgrid: false
                        },
                        height: 200 + foundSites.length * 30,
                        margin: {t: 60, b: 60, l: 100, r: 40},
                        paper_bgcolor: 'white',
                        plot_bgcolor: '#fafafa',
                        font: {family: '-apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif'}
                    };

                    Plotly.newPlot('restriction-map', traces, mapLayout, config);
                }
            }'''


def generate_table_sorting_code():
    """Generate table sorting functionality code."""
    return '''
            // Table sorting functionality
            const sortableTable = document.getElementById('candidates-table');
            if (sortableTable) {
                let currentSort = { column: null, ascending: true };

                // Add click handlers to sortable headers
                const headers = sortableTable.querySelectorAll('th.sortable');
                headers.forEach(header => {
                    header.style.cursor = 'pointer';
                    header.addEventListener('click', function() {
                        const sortType = this.getAttribute('data-sort');
                        sortTable(sortType, this);
                    });
                });

                function sortTable(sortType, headerElement) {
                    const tbody = sortableTable.querySelector('tbody');
                    const rows = Array.from(tbody.querySelectorAll('tr'));

                    // Determine sort direction
                    let ascending = true;
                    if (currentSort.column === sortType) {
                        ascending = !currentSort.ascending;
                    }
                    currentSort = { column: sortType, ascending: ascending };

                    // Sort rows
                    rows.sort((a, b) => {
                        let aValue, bValue;

                        switch(sortType) {
                            case 'sample':
                                aValue = parseInt(a.getAttribute('data-sample'));
                                bValue = parseInt(b.getAttribute('data-sample'));
                                break;
                            case 'mfe':
                                aValue = parseFloat(a.getAttribute('data-mfe'));
                                bValue = parseFloat(b.getAttribute('data-mfe'));
                                break;
                            case 'cai':
                                aValue = parseFloat(a.getAttribute('data-cai'));
                                bValue = parseFloat(b.getAttribute('data-cai'));
                                break;
                            case 'gc':
                                aValue = parseFloat(a.getAttribute('data-gc'));
                                bValue = parseFloat(b.getAttribute('data-gc'));
                                break;
                            default:
                                return 0;
                        }

                        if (ascending) {
                            return aValue - bValue;
                        } else {
                            return bValue - aValue;
                        }
                    });

                    // Update arrow indicators
                    headers.forEach(h => {
                        const arrow = h.querySelector('.sort-arrow');
                        if (arrow) {
                            arrow.textContent = '';
                            arrow.classList.remove('asc', 'desc');
                        }
                    });

                    const currentArrow = headerElement.querySelector('.sort-arrow');
                    if (currentArrow) {
                        currentArrow.textContent = ascending ? '▲' : '▼';
                        currentArrow.classList.add(ascending ? 'asc' : 'desc');
                    }

                    // Clear and re-append sorted rows
                    tbody.innerHTML = '';
                    rows.forEach(row => tbody.appendChild(row));

                    // Highlight sorted column
                    headers.forEach(h => h.classList.remove('sorted'));
                    headerElement.classList.add('sorted');
                }
            }'''


def generate_forna_selector_code():
    """Generate Forna server selector functionality."""
    return '''
            // Forna server selector
            const fornaSelect = document.getElementById('forna-server-select');
            const fornaBtn = document.getElementById('show-forna-btn');
            const fornaContainer = document.getElementById('forna-container');
            const fornaIframe = document.getElementById('forna-iframe');

            if (fornaSelect && fornaBtn && fornaContainer && fornaIframe) {
                // Enable button when server is selected
                fornaSelect.addEventListener('change', function() {
                    if (this.value) {
                        fornaBtn.disabled = false;
                        fornaBtn.classList.add('btn-primary');
                    } else {
                        fornaBtn.disabled = true;
                        fornaBtn.classList.remove('btn-primary');
                        fornaContainer.style.display = 'none';
                    }
                });

                // Show iframe when button is clicked
                fornaBtn.addEventListener('click', function() {
                    const selectedServer = fornaSelect.value;
                    if (selectedServer && reportData.results && reportData.results.primary) {
                        const sequence = reportData.results.primary.sequence;
                        const structure = reportData.results.primary.structure;

                        // Build URL based on selected server
                        let url;
                        if (selectedServer.includes('pub-forna.qbio.io')) {
                            // Seoul National University server
                            url = `${selectedServer}?id=url/pldesign&sequence=${encodeURIComponent(sequence)}&structure=${encodeURIComponent(structure)}`;
                        } else {
                            // University of Vienna server
                            url = `${selectedServer}?id=url/pldesign&sequence=${encodeURIComponent(sequence)}&structure=${encodeURIComponent(structure)}`;
                        }

                        // Set iframe source and show container
                        fornaIframe.src = url;
                        fornaContainer.style.display = 'block';

                        // Add loading indicator
                        fornaContainer.style.position = 'relative';
                        const loadingDiv = document.createElement('div');
                        loadingDiv.className = 'loading-indicator';
                        loadingDiv.innerHTML = 'Loading visualization...';
                        loadingDiv.style.cssText = 'position: absolute; top: 50%; left: 50%; transform: translate(-50%, -50%); background: rgba(255,255,255,0.9); padding: 20px; border-radius: 8px; box-shadow: 0 2px 8px rgba(0,0,0,0.1); z-index: 10;';
                        fornaContainer.appendChild(loadingDiv);

                        // Remove loading indicator when iframe loads
                        fornaIframe.addEventListener('load', function() {
                            const loader = fornaContainer.querySelector('.loading-indicator');
                            if (loader) {
                                loader.remove();
                            }
                        });

                        // Scroll to visualization
                        fornaContainer.scrollIntoView({ behavior: 'smooth', block: 'center' });
                    }
                });
            }'''