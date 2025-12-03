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
from pldesign import run_design
import tqdm
import os
from pathlib import Path

TESTS_DIR = Path(__file__).parent
DATASET_PATH = {
    'vienna': TESTS_DIR / 'testset-vienna.csv',
    'ld': TESTS_DIR / 'testset-ld.csv',
}
COMPARISON_KEYS = ['sequence', 'structure', 'mfe', 'cai']
NUM_THREADS = os.cpu_count()


@pytest.fixture(params=['vienna', 'ld'])
def test_data(request):
    mode = request.param
    path = DATASET_PATH[mode]
    if not path.is_file():
        pytest.fail(f'Test data file not found at: {path}')

    return mode, pd.read_csv(path)


def test_design_basic(test_data):
    mode, test_data = test_data
    datarow = test_data.iloc[0]

    actual = run_design(protein=datarow['protein'] + '*',
                        ldlambda=datarow['lambda'],
                        skip_vienna_reevaluation=(mode != 'vienna'),
                        quiet=True)
    expected = datarow[COMPARISON_KEYS].to_dict()

    assert isinstance(actual, dict), 'call_design should return a dictionary'

    for key in COMPARISON_KEYS:
        assert key in actual, f'Key "{key}" not found in actual result'
        assert actual[key] == pytest.approx(expected[key], abs=1e-3)


def test_design_many(test_data):
    mode, test_data = test_data
    results = {}

    num_rows_to_test = min(len(test_data), 2 * NUM_THREADS)
    if num_rows_to_test < len(test_data):
        test_data = test_data.sample(num_rows_to_test, random_state=0).reset_index(drop=True)

    with futures.ThreadPoolExecutor(max_workers=NUM_THREADS) as executor, \
            tqdm.tqdm(total=len(test_data), desc='test_design_full()') as pbar:

        future_to_idx = {
            executor.submit(run_design, row['protein'] + '*',
                            ldlambda=row['lambda'], quiet=True,
                            skip_vienna_reevaluation=(mode != 'vienna')): idx
            for idx, row in test_data.iterrows()
        }

        for future in futures.as_completed(future_to_idx):
            idx = future_to_idx[future]
            try:
                actual = future.result()
                assert isinstance(actual, dict), f'call_design for index {idx} did not return a dictionary'
                results[idx] = actual

            except Exception as exc:
                pytest.fail(f'Thread for index {idx} generated an exception: {exc}')

            pbar.update(1)

    for idx, actual in results.items():
        datarow = test_data.iloc[idx]
        expected = datarow[COMPARISON_KEYS].to_dict()

        for key in COMPARISON_KEYS:
             assert key in actual, f'Key "{key}" not found in actual result for index {idx}'
             assert actual[key] == pytest.approx(expected[key], abs=1e-3), \
                 f'Mismatch for key "{key}" at index {idx}'
