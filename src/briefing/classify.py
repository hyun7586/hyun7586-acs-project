"""G4: classify issues with the local model. stub: everything 'unclassified'."""
from .models import Tagged


def classify(cfg, issues):
    return [Tagged(i, "unclassified") for i in issues]
