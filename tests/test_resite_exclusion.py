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

import pytest
import pandas as pd
from concurrent import futures
from pldesign import run_design, resite
import tqdm
import re
import os
from pathlib import Path

TESTS_DIR = Path(__file__).parent
DATASET_PATH = TESTS_DIR / 'testset-ld.csv'
NUM_THREADS = os.cpu_count()

EXCLUDE_PATTERNS = [
    # XXX: Disable some tests temporarily until the problems are fixed.
    #['GCTAGC'],
    #['GAATTC', 'GGATCC'],
    ['TTTTT'],
    #['GAATTC', 'GGATCC', 'GCGC', 'TTTTT'],
]

BLACKLIST = [ # For a few sequences, it is impossible to remove some set
    ('LYLGF', ['GAATTC', 'GGATCC']),
    ('ALCAP', ['GAATTC', 'GGATCC']),
    ('QFDFC', ['GAATTC', 'GGATCC']),
    ('NVIIE', ['GAATTC', 'GGATCC']),
    ('RNYPP', ['GAATTC', 'GGATCC']),
    ('HMHFR', ['GAATTC', 'GGATCC']),
    ('PQCKT', ['GAATTC', 'GGATCC']),
]


@pytest.fixture(scope='module')
def test_data():
    path = DATASET_PATH
    if not path.is_file():
        pytest.fail(f'Test data file not found at: {path}')

    return pd.read_csv(path)

def check_patterns_removed(sequence, patterns):
    sequence = sequence.upper().replace('U', 'T')

    for pat in patterns:
        pat = ''.join([resite.IUPAC_PATTERNS.get(base, base) for base in pat])
        if re.search(pat, sequence):
            return False

    return True

def test_restriction_exclusion_single(test_data):
    datarow = test_data.iloc[0]

    for patternset in EXCLUDE_PATTERNS:
        result = run_design(protein=datarow['protein'] + '*',
                            ldlambda=datarow['lambda'],
                            skip_vienna_reevaluation=True,
                            exclude_patterns=patternset,
                            quiet=True)

        assert check_patterns_removed(result['sequence'], patternset), \
            'Patterns not excluded in sequence'

def test_restriction_exclusion_many(test_data):
    num_rows_to_test = min(len(test_data), NUM_THREADS)
    if num_rows_to_test < len(test_data):
        test_data = test_data.sample(num_rows_to_test, random_state=0).reset_index(drop=True)

    with futures.ThreadPoolExecutor(max_workers=NUM_THREADS) as executor, \
            tqdm.tqdm(total=len(test_data) * len(EXCLUDE_PATTERNS),
                      desc='test_design_full()') as pbar:

        for patternset in EXCLUDE_PATTERNS:
            future_to_idx = {
                executor.submit(run_design, row['protein'] + '*',
                                ldlambda=row['lambda'], quiet=True,
                                exclude_patterns=patternset,
                                skip_vienna_reevaluation=True): idx
                for idx, row in test_data.iterrows()
                if (row['protein'][:5], patternset) not in BLACKLIST
            }

            for future in futures.as_completed(future_to_idx):
                idx = future_to_idx[future]
                try:
                    result = future.result()
                    assert isinstance(result, dict), f'call_design for index {idx} did not return a dictionary'

                except Exception as exc:
                    pytest.fail(f'Thread for index {idx} generated an exception: {exc}')

                assert check_patterns_removed(result['sequence'], patternset), \
                    'Patterns not excluded in sequence'

                pbar.update(1)
