# Repo and data-analysis ideas

Inference, based on the repo index and the setlist analysis.

## Repo ideas
1. **Lineage-aware merge DB.** One SQLite with a row per (show, lineage, song, position, segue flag) plus a consensus view. Keeps provenance per row so disagreements stay queryable. Inputs already pinned in `data/`.
2. **Source registry.** A table of every repo, commit, licence and derivation edge (copy of, scraped from). `discovery/repos.json` is the seed. Reject any dataset with no declared upstream.
3. **Canonical song table as a shared artifact.** Alias map from `code/canon.py`, extended with titles from deadbot `songs.csv`, JerryBase and setlist.fm data.
4. **Reproducibility harness.** Pin `PYTHONHASHSEED`, add a `make analysis` target and hash-check outputs. Fixes weakness W4.
5. **Licence audit before any redistribution.** Most repos have no LICENSE file; `data/` is for local use only.

## Data-analysis ideas
1. **Rerun the per-decade analysis with the new lineages** (deadbot performances, deadlyarchive setlists, JerryBase via luke-galt, DeadBase XI OCR, setlist.fm via deadrank). Test whether the 1970s affinity result (exactly at the BH threshold) survives.
2. **Segue network.** Only DL and the 1990s CMU files carry segues. Build a directed graph per era, test transition probabilities against a within-show shuffle.
3. **Set position model.** Opener, closer and drums/space slot rates per song per year; flag songs whose slot habit explains their co-occurrence.
4. **Recording-vs-setlist coverage.** deadbot and deadlyarchive link recordings to shows. Quantify which shows have a soundboard, and whether survival of a show in the archive correlates with song mix.
5. **Song debut and retirement curves.** First and last play per song; compare across lineages to estimate date error.
6. **Cross-lineage disagreement as a measurement.** Use the exclusive-agreement structure (DL-AO, CMU-SN) to estimate per-lineage error rates by year.
7. **Tour geography.** cdhaskett geocoded venues and the touring-map repo: song mix by region, state, venue size.
