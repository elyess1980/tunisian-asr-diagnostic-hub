"""List word differences (after rules A to E). Deterministic."""
import jiwer

from tools.normalize import normalize


def find_differences(reference: str, hypothesis: str) -> list[dict]:
    ref, hyp = normalize(reference).split(), normalize(hypothesis).split()
    out = jiwer.process_words(" ".join(ref), " ".join(hyp))
    pairs = []
    for chunk in out.alignments[0]:
        if chunk.type == "equal":
            continue
        left = ref[chunk.ref_start_idx:chunk.ref_end_idx]
        right = hyp[chunk.hyp_start_idx:chunk.hyp_end_idx]
        for i in range(max(len(left), len(right))):
            pairs.append((left[i] if i < len(left) else "", right[i] if i < len(right) else ""))
    return [{"index": i, "reference": a, "hypothesis": b} for i, (a, b) in enumerate(pairs)]
