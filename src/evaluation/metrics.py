from sklearn.metrics import accuracy_score, confusion_matrix, precision_recall_fscore_support

LABELS = ["SUPPORTS", "REFUTES"]


def evaluate(gold, predicted):
    """Accuracy, precision/recall/F1 per class, macro F1 and the confusion matrix.

    Answers that could not be parsed (None) count as wrong. We map them to "INVALID"
    so sklearn treats them as a wrong label, and we report how many there were.
    """
    predicted = [p if p in LABELS else "INVALID" for p in predicted]
    precision, recall, f1, _ = precision_recall_fscore_support(
        gold, predicted, labels=LABELS, zero_division=0
    )
    matrix = confusion_matrix(gold, predicted, labels=LABELS + ["INVALID"])
    return {
        "n": len(gold),
        "invalid": predicted.count("INVALID"),
        "accuracy": accuracy_score(gold, predicted),
        "macro_f1": f1.mean(),
        "precision": dict(zip(LABELS, precision)),
        "recall": dict(zip(LABELS, recall)),
        "f1": dict(zip(LABELS, f1)),
        # rows = gold (SUPPORTS, REFUTES), columns = predicted (SUPPORTS, REFUTES, INVALID)
        "confusion_matrix": matrix[:2].tolist(),
    }


def metrics_table(results_by_system):
    """Markdown table with one row per system."""
    lines = [
        "| System | n | Accuracy | Macro F1 | F1 SUPPORTS | F1 REFUTES | Invalid |",
        "|---|---|---|---|---|---|---|",
    ]
    for system, m in results_by_system.items():
        lines.append(
            f"| {system} | {m['n']} | {m['accuracy']:.3f} | {m['macro_f1']:.3f} | "
            f"{m['f1']['SUPPORTS']:.3f} | {m['f1']['REFUTES']:.3f} | {m['invalid']} |"
        )
    return "\n".join(lines)
