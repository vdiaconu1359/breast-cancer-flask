"""Ordered feature schema for the original Wisconsin dataset."""

FEATURES = {
    "ClumpThickness": "Clump thickness",
    "UniformCellSize": "Uniformity of cell size",
    "UniformCellShape": "Uniformity of cell shape",
    "MarginalAdhesion": "Marginal adhesion",
    "SingleEpithelialCellSize": "Single epithelial cell size",
    "BareNuclei": "Bare nuclei",
    "BlandChromatin": "Bland chromatin",
    "NormalNucleoli": "Normal nucleoli",
    "Mitoses": "Mitoses",
}

CLASS_LABELS = {0: "Benign", 1: "Malignant"}
