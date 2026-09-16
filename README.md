# Supplementary Reproducibility Package

This public package provides the supplementary files needed to inspect and partially reproduce the IEEE Access revision on quantitative THz inversion of SIR-XLPE interfacial air gaps in cable terminations.

## Directory structure

- `reproducibility/`: feature definitions, clean analysis check code, gated-fusion parameters, THz-TDS material dispersion parameters, FDTD script templates, independent blind-test files, and FDTD model settings.
- `feature_maps/`: individual heat-map figures for the 11 interpretable time-domain features.
- `other_attachments/`: small supporting records that explain supplementary numbering or software automation feasibility.

## Reproducibility notes

The package does not include Word manuscripts, author response files, editorial correspondence, PDF files, local project paths, or commercial Ansys Lumerical project files. The FDTD `.lsf` files are script templates and require a local Ansys Lumerical FDTD installation and a rebuilt model consistent with the settings in `S7_fdtd_model_settings`.

To verify the uploaded result files, run:

```bash
python reproducibility/S2_analysis_code/run_reproducibility_checks.py
```

The check script uses only relative paths inside this repository. It verifies the gate-parameter file, material workbook, independent blind-test prediction table, field-severity summary, and waveform checksums.

## Supplementary mapping

- S1: 11 time-domain feature definitions.
- S2: public reproducibility check code.
- S3: gate standardization parameters, coefficients, hyperparameters, and random seed.
- S4: THz-TDS-derived SIR/XLPE material dispersion parameters.
- S5: FDTD 208-point parameter-scan script template.
- S6: 24 pre-specified maximin Latin-hypercube blind-test coordinates, protocol, waveforms, predictions, metrics, and figures.
- S7: FDTD model, source, mesh, boundary, and time-window settings.
- S8: Lumerical automation feasibility record; this record is not used as performance evidence.
