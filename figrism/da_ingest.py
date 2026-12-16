"""Moved to ``figrism_omics.da_ingest`` (roadmap 6a.1, omics domain pack).

This alias keeps ``figrism.da_ingest`` imports working for one minor version;
import from ``figrism_omics.da_ingest`` instead.
"""
import sys
import warnings

from figrism_omics import da_ingest as _moved

warnings.warn("figrism.da_ingest moved to figrism_omics.da_ingest; update the import "
              "(this alias will be removed)", DeprecationWarning, stacklevel=2)
sys.modules[__name__] = _moved
