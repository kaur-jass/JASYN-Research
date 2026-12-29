# Stage 2 Data Audit Protocol (`research/data_audit/`)

This directory holds research-specific definitions for the Stage 2 inventory,
data-quality, and nine-area research sufficiency audit. Reusable auditing code
lives under `src/jasyn/data_quality/`.

## Audit Scope

- **Corpus**: All accessible, non-protected files under `data/` (161 accessible; 18 restricted/excluded).
- **Immutability**: `data/` is strictly read-only. All machine-readable audit outputs write to `outputs/data_audit/`; formal reports write to `reports/stage_2/`.
- **Nine Research Areas Evaluated**:
  - Primary: A (Independent agent economies), B (Behavioural diffusion & knowledge adoption), C (Cross-community relationship reconstruction).
  - Supporting: D (Human influence), E (Knowledge sharing), F (Spam & manipulation), G (Social persistence), H (Collective problem-solving), I (Security, trust & governance).
- **Evidentiary Discipline**: Missing archives are never treated as zero activity; advertised offers are never treated as completed transactions; text similarity is never treated as adoption; co-occurrence is never treated as coordination.
