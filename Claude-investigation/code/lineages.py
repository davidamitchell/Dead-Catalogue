"""Lineage list shared by build/run/recordcv. Default is the frozen four-lineage run.
Phase 2 adds SF (setlist.fm), JB (JerryBase), DA (deadlyarchive): GD_LINS=DL,CMU,SN,AO,SF,JB,DA
Lineages without segue markers are listed in NO_SEGUE."""

import os

LINS = os.environ.get("GD_LINS", "DL,CMU,SN,AO").split(",")
NO_SEGUE = {"DA"}
SEGINFO = {lin for lin in LINS if lin not in NO_SEGUE}
# Lineages treated as copies of another for completeness agreement (identical setlist rate 96% vs 60-80% for all other pairs).
FAMILY = {"JB": "DL"}


def fam(lin):
    return FAMILY.get(lin, lin)
