#!/usr/bin/env python3
from curve_runtime import run_curve
from hierarchical_methods import CurveMethods, configure_birch

if __name__ == '__main__':
    run_curve('birch', lambda data, k, args: CurveMethods(data, args).fit('birch', k), configure_birch)
