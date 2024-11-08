#!/bin/bash

# Remove former distributions
rm dist/gridding-py-*
rm dist/gridding_py-*

# Publish library to PyPI

python3 -m build
python3 -m twine upload dist/*
