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

"""CSS styles for HTML reports."""


def get_css_styles():
    """Return the complete CSS styles for the report."""
    return '''
        /* Basic CSS Reset and Styling */
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
            line-height: 1.6;
            color: #333;
            background: #f5f5f5;
        }

        .page-header {
            background: linear-gradient(135deg, #1e3c72 0%, #2a5298 100%);
            color: white;
            padding: 3rem 2rem;
            text-align: center;
            position: relative;
            overflow: hidden;
        }

        .page-header::before {
            content: '';
            position: absolute;
            top: 0;
            left: 0;
            right: 0;
            bottom: 0;
            background: url('data:image/svg+xml,<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100" opacity="0.03"><text x="10" y="20" font-family="monospace" font-size="4" fill="white">AUGCAUGCAUGC</text><text x="5" y="30" font-family="monospace" font-size="4" fill="white">GCUAGCUAGCUA</text><text x="15" y="40" font-family="monospace" font-size="4" fill="white">UAGCUAGCUAGC</text><text x="8" y="50" font-family="monospace" font-size="4" fill="white">CAUGCAUGCAUG</text><text x="12" y="60" font-family="monospace" font-size="4" fill="white">AUGCAUGCAUGC</text><text x="3" y="70" font-family="monospace" font-size="4" fill="white">GCUAGCUAGCUA</text><text x="18" y="80" font-family="monospace" font-size="4" fill="white">UAGCUAGCUAGC</text><text x="6" y="90" font-family="monospace" font-size="4" fill="white">CAUGCAUGCAUG</text></svg>');
            pointer-events: none;
        }

        .project-name {
            font-size: 2.8rem;
            margin-bottom: 0.5rem;
            font-weight: 700;
            letter-spacing: -0.5px;
            color: white;
            text-shadow: 0 2px 6px rgba(0,0,0,0.3);
        }

        .project-tagline {
            font-size: 1.3rem;
            margin-bottom: 2rem;
            font-weight: 400;
            color: white;
            opacity: 0.95;
            text-shadow: 0 1px 3px rgba(0,0,0,0.25);
        }

        .metrics-highlight {
            display: inline-block;
            background: rgba(255, 255, 255, 0.15);
            padding: 0.3rem 0.8rem;
            border-radius: 20px;
            margin: 0 0.3rem;
            font-weight: 500;
            backdrop-filter: blur(10px);
        }

        .btn {
            display: inline-block;
            padding: 0.75rem 1.5rem;
            margin: 0.25rem;
            background: rgba(255, 255, 255, 0.95);
            color: #1e3c72;
            text-decoration: none;
            border-radius: 6px;
            transition: all 0.3s;
            font-weight: 500;
            box-shadow: 0 2px 8px rgba(0,0,0,0.15);
        }

        .btn:hover {
            background: white;
            transform: translateY(-2px);
            box-shadow: 0 4px 12px rgba(0,0,0,0.2);
        }

        .main-content {
            max-width: 1200px;
            margin: 0 auto;
            padding: 2rem;
        }

        section {
            background: white;
            margin: 2rem 0;
            padding: 2rem;
            border-radius: 8px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }

        h1 {
            color: #1e3c72;
            margin-bottom: 1.5rem;
            padding-bottom: 0.5rem;
            border-bottom: 2px solid #e8f4fd;
            font-weight: 400;
        }

        h2 {
            color: #555;
            margin: 1.5rem 0 1rem 0;
        }

        table {
            width: 100%;
            border-collapse: collapse;
            margin: 1rem 0;
        }

        th {
            background: #f8f9fa;
            padding: 0.75rem;
            text-align: left;
            font-weight: 600;
        }

        td {
            padding: 0.75rem;
            border-bottom: 1px solid #eee;
        }

        tr:hover {
            background: #f8f9fa;
        }

        .metrics-table {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 1rem;
            margin: 1rem 0;
        }

        .metric-card {
            background: #f8f9fa;
            padding: 1rem;
            border-radius: 4px;
            border-left: 4px solid #2a5298;
        }

        .metric-label {
            font-size: 0.9rem;
            color: #666;
            margin-bottom: 0.25rem;
        }

        .metric-value {
            font-size: 1.5rem;
            font-weight: bold;
            color: #333;
        }

        .metric-change {
            font-size: 0.9rem;
            margin-top: 0.25rem;
        }

        .positive {
            color: #28a745;
        }

        .negative {
            color: #dc3545;
        }

        .sequence-display {
            font-family: 'Courier New', monospace;
            background: #f8f9fa;
            padding: 1rem;
            border-radius: 4px;
            word-break: break-all;
            max-height: 300px;
            overflow-y: auto;
            font-size: 0.9rem;
            line-height: 1.4;
        }

        .structure-display {
            font-family: 'Courier New', monospace;
            background: #f8f9fa;
            padding: 1rem;
            border-radius: 4px;
            word-break: break-all;
            max-height: 200px;
            overflow-y: auto;
            font-size: 0.9rem;
        }

        .footer {
            text-align: center;
            padding: 2rem;
            color: #666;
            font-size: 0.9rem;
        }

        .footer a {
            color: #2a5298;
            text-decoration: none;
        }

        .footer a:hover {
            text-decoration: underline;
        }

        @media (max-width: 768px) {
            .page-header {
                padding: 2rem 1rem;
            }

            .project-name {
                font-size: 1.8rem;
            }

            .main-content {
                padding: 1rem;
            }

            section {
                padding: 1rem;
            }
        }

        /* Sortable table styles */
        .sortable-table th.sortable {
            cursor: pointer;
            user-select: none;
            position: relative;
            padding-right: 20px;
        }

        .sortable-table th.sortable:hover {
            background: #e8f4fd;
        }

        .sortable-table th.sorted {
            background: #e8f4fd;
        }

        .sort-arrow {
            position: absolute;
            right: 8px;
            top: 50%;
            transform: translateY(-50%);
            font-size: 0.8em;
            color: #666;
        }

        .sort-arrow.asc {
            color: #2a5298;
        }

        .sort-arrow.desc {
            color: #2a5298;
        }

        /* Structure visualization controls */
        .structure-viz-controls {
            display: flex;
            align-items: center;
            gap: 10px;
            margin: 1rem 0;
        }

        .structure-viz-controls select {
            flex: 1;
            max-width: 400px;
            padding: 8px 12px;
            border: 1px solid #ddd;
            border-radius: 4px;
            font-size: 14px;
            background: white;
            cursor: pointer;
        }

        .structure-viz-controls select:focus {
            outline: none;
            border-color: #2a5298;
            box-shadow: 0 0 0 2px rgba(42, 82, 152, 0.1);
        }

        .btn-inline {
            padding: 8px 20px;
            background: #f0f0f0;
            color: #666;
            border: 1px solid #ddd;
            border-radius: 4px;
            font-size: 14px;
            font-weight: 500;
            cursor: not-allowed;
            transition: all 0.2s;
        }

        .btn-inline:not(:disabled) {
            cursor: pointer;
        }

        .btn-inline:not(:disabled):hover {
            background: #e0e0e0;
        }

        .btn-inline.btn-primary {
            background: #2a5298;
            color: white;
            border-color: #2a5298;
            cursor: pointer;
        }

        .btn-inline.btn-primary:hover {
            background: #1e3c72;
            border-color: #1e3c72;
        }

        #forna-container {
            position: relative;
            min-height: 600px;
        }

        /* Table styles for analysis sections */
        .codon-table, .restriction-table, .features-table {
            width: 100%;
            border-collapse: collapse;
            margin: 20px 0;
        }

        .codon-table th, .codon-table td,
        .restriction-table th, .restriction-table td,
        .features-table th, .features-table td {
            border: 1px solid #ddd;
            padding: 8px;
            text-align: left;
        }

        .codon-table th, .restriction-table th, .features-table th {
            background-color: #f5f5f5;
            font-weight: 600;
        }

        .codon-table .aa-cell {
            background-color: #fafafa;
            font-weight: 600;
            text-align: center;
        }

        .codon-table .high {
            color: #ff6b6b;
            font-weight: 600;
        }

        .codon-table .low {
            color: #4ECDC4;
        }

        /* Codon sequence view styles */
        .codon-usage-legend {
            margin: 1rem 0;
            display: flex;
            gap: 2rem;
            font-size: 0.9em;
            flex-wrap: wrap;
        }

        .legend-item {
            display: flex;
            align-items: center;
            gap: 0.5rem;
        }

        .codon-box {
            display: inline-block;
            width: 20px;
            height: 20px;
            border: 1px solid #ddd;
        }

        .codon-box.very-rare {
            background-color: #ff4444;
        }

        .codon-box.rare {
            background-color: #ff8800;
        }

        .codon-box.uncommon {
            background-color: #ffdd00;
        }

        .codon-box.common {
            background-color: #ffffff;
        }

        #codon-sequence-view {
            font-family: 'Courier New', Courier, monospace;
            background: #f8f9fa;
            padding: 1rem;
            border-radius: 4px;
            overflow-x: auto;
        }

        .codon-line {
            margin-bottom: 1.5rem;
        }

        .amino-acid-line {
            font-family: 'Courier New', Courier, monospace;
            font-size: 1.1em;
            color: #999;
            margin-bottom: 0.2rem;
            white-space: pre;
        }

        .rna-sequence-line {
            font-family: 'Courier New', Courier, monospace;
            font-size: 1.1em;
            line-height: 1.8;
            white-space: pre;
        }

        .codon {
            display: inline-block;
            width: 3ch;
            padding: 2px 2px;
            margin: 0 1ch 0 0;
            border-radius: 2px;
            text-align: center;
        }

        .codon.very-rare {
            background-color: #ff4444;
            color: white;
        }

        .codon.rare {
            background-color: #ff8800;
            color: white;
        }

        .codon.uncommon {
            background-color: #ffdd00;
            color: black;
        }

        .position-label {
            font-size: 0.8em;
            color: #999;
            margin-right: 1rem;
            display: inline-block;
            width: 4rem;
            text-align: right;
        }

        .restriction-table .found {
            color: #ff6b6b;
            font-weight: 600;
        }

        .restriction-table .not-found {
            color: #45B7D1;
        }

        .restriction-table code {
            background-color: #f5f5f5;
            padding: 2px 4px;
            border-radius: 3px;
            font-family: monospace;
        }

        /* Enhanced print styles */
        @media print {
            /* Page setup */
            @page {
                margin: 1in;
                size: letter;
            }

            /* Reset colors for print */
            * {
                -webkit-print-color-adjust: exact !important;
                print-color-adjust: exact !important;
            }

            body {
                background: white !important;
                color: black !important;
                font-size: 11pt;
                line-height: 1.5;
            }

            /* Header adjustments */
            .page-header {
                background: white !important;
                color: black !important;
                border-bottom: 3px solid #333;
                padding: 1rem 0 !important;
                page-break-after: avoid;
                position: relative;
            }

            .page-header::before {
                display: none;
            }

            .project-name {
                color: black !important;
                text-shadow: none !important;
                font-size: 24pt;
                margin-bottom: 0.5rem;
            }

            .project-tagline {
                color: #333 !important;
                text-shadow: none !important;
                font-size: 12pt;
            }

            .metrics-highlight {
                background: #f0f0f0 !important;
                color: black !important;
                text-shadow: none !important;
                border: 1px solid #333;
            }

            /* Hide interactive elements */
            .btn-group,
            .btn {
                display: none !important;
            }

            /* Section styling */
            section {
                page-break-inside: avoid;
                box-shadow: none !important;
                border: 1px solid #999;
                margin: 1rem 0 !important;
                padding: 1rem !important;
            }

            /* Keep headings with content */
            h1, h2, h3, h4, h5, h6 {
                color: black !important;
                page-break-after: avoid;
                page-break-inside: avoid;
                margin-top: 1rem;
            }

            h1 {
                font-size: 18pt;
                border-bottom: 2px solid #333;
            }

            h2 {
                font-size: 14pt;
            }

            h3 {
                font-size: 12pt;
            }

            /* Table improvements */
            table {
                width: 100%;
                border-collapse: collapse;
                page-break-inside: avoid;
                font-size: 10pt;
            }

            th, td {
                border: 1px solid #333 !important;
                padding: 0.5rem !important;
            }

            th {
                background: #e0e0e0 !important;
                color: black !important;
                font-weight: bold;
            }

            tr:hover {
                background: transparent !important;
            }

            /* Sequence and structure display */
            .sequence-display,
            .structure-display {
                background: #f8f8f8 !important;
                border: 1px solid #333;
                padding: 0.5rem;
                max-height: none !important;
                overflow: visible !important;
                page-break-inside: auto;
                word-wrap: break-word;
                font-size: 9pt;
            }

            /* Metrics display */
            .metric-card {
                background: white !important;
                border: 1px solid #333 !important;
                page-break-inside: avoid;
            }

            .positive {
                color: black !important;
                font-weight: bold;
            }

            .positive::before {
                content: "↑ ";
            }

            .negative {
                color: black !important;
                font-weight: bold;
            }

            .negative::before {
                content: "↓ ";
            }

            /* Hide iframes and interactive content */
            iframe {
                display: none !important;
            }

            /* Plotly charts print adjustment */
            #local-metrics-plot,
            #candidates-scatter,
            #nucleotide-pie-chart,
            #codon-heatmap,
            #adaptive-sampling-plot,
            #masking-heatmap,
            #rscu-chart,
            #restriction-map {
                min-height: 300px !important;
                page-break-inside: avoid;
            }

            /* Footer styling */
            .footer {
                margin-top: 2rem;
                padding-top: 1rem;
                border-top: 2px solid #333;
                page-break-before: avoid;
                font-size: 10pt;
            }

            .footer a {
                color: black !important;
                text-decoration: underline;
            }

            /* Remove link URLs */
            a[href]:after {
                content: none !important;
            }

            /* Special tables */
            .codon-table,
            .restriction-table,
            .features-table {
                font-size: 9pt;
            }

            .codon-table .high,
            .restriction-table .found {
                color: black !important;
                font-weight: bold;
                text-decoration: underline;
            }

            .codon-table .low,
            .restriction-table .not-found {
                color: #666 !important;
            }

            /* Ensure main content sections have proper breaks */
            #task-info,
            #optimized-sequence,
            #candidates,
            #sequence-statistics,
            #parameters {
                page-break-after: auto;
            }

            /* Keep critical info together */
            #task-info table,
            #optimized-sequence > h2:first-of-type + table {
                page-break-inside: avoid;
            }
        }
    '''