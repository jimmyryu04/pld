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

from pldesign.pldesign import ParalinearDesign
import random
import numpy as np
import pandas as pd
import tqdm

ALPHABET = 'ACDEFGHIKLMNPQRSTVWY'

def random_sequence(length, alphabet=ALPHABET):
    return ''.join(random.choice(alphabet) for _ in range(length))

def run_design(sequence, ldlambda, caigamma=1):
    with ParalinearDesign(
            protein=sequence + '*',
            utr3='',
            ldlambda=ldlambda,
            caigamma=caigamma,
            codonusage_filename=None,
            allow_no_stop=False,
            minimum_rscu=0,
            minimum_cai_weight=0,
            quiet=True) as design:

        return design.run([])


if __name__ == '__main__':
    NUM_SEQUENCES = 100
    LENGTH_MEAN = 150
    LENGTH_STD = 50
    LENGTH_MIN = 10

    LAMBDA_MIN = 0
    LAMBDA_MAX = 10

    np.random.seed(0)
    random.seed(0)

    lengths = np.random.normal(LENGTH_MEAN, LENGTH_STD, NUM_SEQUENCES).astype(int)
    lengths = pd.Series(lengths.clip(LENGTH_MIN))

    sequences = lengths.apply(random_sequence).to_frame('sequence')
    sequences['lambda'] = np.hstack([[0], np.random.uniform(LAMBDA_MIN, LAMBDA_MAX, NUM_SEQUENCES - 1)])
    sequences['lambda'] = sequences['lambda'].round(1)

    design_results = {}
    for idx, row in tqdm.tqdm(sequences.iterrows(), total=len(sequences)):
        res = run_design(row['sequence'], row['lambda'])
        design_results[idx] = res

    design_results = pd.DataFrame(design_results)
    pd.concat([sequences, design_results.T], axis=1).to_csv('tests/input-random1.csv', index=False)
