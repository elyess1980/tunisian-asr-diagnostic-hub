"""Streamlit web interface for Tunisian ASR Diagnostic Hub."""
from __future__ import annotations

import csv
import io
import tempfile
import zipfile
from pathlib import Path

import streamlit as st

from agents.differences import find_differences
from orchestration.review import FIELDS, SEVERITY_FR, approved
from orchestration.run import fingerprint, p95
from scripts.export_powerbi import HEADERS, build as build_powerbi_tables
from tools.csv_loader import CsvError, load_clips
from tools.metrics import ClipMetrics, measure, weekly_wer
from tools.schemas import Clip

SAMPLE_CSV_PATH = Path(__file__).resolve().parent / "data" / "sample.csv"
DECISION_OPTIONS = ["", "oui", "non"]
SEVERITY_OPTIONS = ["", *SEVERITY_FR.values()]


def parse_uploaded_csv(content: bytes) -> list[Clip]:
    """Validate and load clips from raw CSV bytes using tools.csv_loader."""
    with tempfile.NamedTemporaryFile(suffix=".csv", delete=False) as tmp:
        tmp.write(content)
        tmp_path = Path(tmp.name)
    try:
        return load_clips(tmp_path)
    finally:
        tmp_path.unlink(missing_ok=True)


def compute_clip_metrics(
    clips: list[Clip],
) -> tuple[list[ClipMetrics], dict[str, tuple[float, float]]]:
    """Compute per-clip metrics and weekly WER summary."""
    metrics = [measure(clip) for clip in clips]
    weekly = weekly_wer(metrics)
    return metrics, weekly


def build_deterministic_state(clips: list[Clip]) -> dict:
    """Build deterministic diff state compatible with orchestration.review."""
    state: dict = {}
    for clip in clips:
        diffs = find_differences(clip.reference_text, clip.hypothesis_text)
        items = [
            {
                "index": diff["index"],
                "reference": diff["reference"],
                "hypothesis": diff["hypothesis"],
                "category": "other",
                "severity": "medium",
                "correction": diff["reference"],
            }
            for diff in diffs
        ]
        state[clip.clip_id] = {
            "status": "done",
            "fingerprint": fingerprint(clip),
            "items": items,
        }
    return state


def build_review_rows(
    clips: list[Clip],
    state: dict,
    decisions: dict[tuple[str, int], dict[str, str]],
) -> list[dict]:
    """Build review rows in orchestration.review.FIELDS format."""
    rows: list[dict] = []
    for clip in clips:
        entry = state.get(clip.clip_id)
        if not entry or entry.get("status") != "done":
            continue
        for item in entry["items"]:
            key = (clip.clip_id, int(item["index"]))
            override = decisions.get(key, {})
            rows.append(
                {
                    "clip_id": clip.clip_id,
                    "index": item["index"],
                    "empreinte": entry["fingerprint"],
                    "phrase_reference": clip.reference_text,
                    "phrase_modele": clip.hypothesis_text,
                    "mot_reference": item["reference"],
                    "mot_modele": item["hypothesis"],
                    "categorie": item["category"],
                    "gravite": SEVERITY_FR[item["severity"]],
                    "correction": item["correction"],
                    "decision": override.get("decision", ""),
                    "gravite_corrigee": override.get("gravite_corrigee", ""),
                }
            )
    return rows


def export_review_csv(rows: list[dict]) -> bytes:
    """Serialize review rows to UTF-8-SIG semicolon-delimited CSV bytes."""
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=FIELDS, delimiter=";")
    writer.writeheader()
    writer.writerows(rows)
    return buf.getvalue().encode("utf-8-sig")


def export_powerbi_zip(clips: list[Clip], state: dict, rows: list[dict]) -> bytes:
    """Build Power BI star-schema CSVs and package them into a ZIP archive."""
    tables = build_powerbi_tables(clips, state, rows)
    zip_buf = io.BytesIO()
    with zipfile.ZipFile(zip_buf, mode="w", compression=zipfile.ZIP_DEFLATED) as zf:
        for name, table_rows in tables.items():
            csv_buf = io.StringIO()
            writer = csv.DictWriter(csv_buf, fieldnames=HEADERS[name])
            writer.writeheader()
            writer.writerows(table_rows)
            zf.writestr(f"{name}.csv", csv_buf.getvalue().encode("utf-8"))
    return zip_buf.getvalue()


def main() -> None:
    """Render the Streamlit diagnostic hub."""
    st.set_page_config(page_title="Tunisian ASR Diagnostic Hub", layout="wide")
    st.title("Tunisian ASR Diagnostic Hub")

    uploaded = st.sidebar.file_uploader("Upload ASR CSV", type=["csv"])
    use_sample = st.sidebar.checkbox("Use sample dataset (data/sample.csv)", value=uploaded is None)

    clips: list[Clip] = []
    if uploaded is not None:
        try:
            clips = parse_uploaded_csv(uploaded.getvalue())
        except CsvError as exc:
            st.error(f"CSV validation error: {'; '.join(exc.errors)}")
            return
    elif use_sample and SAMPLE_CSV_PATH.exists():
        try:
            clips = load_clips(SAMPLE_CSV_PATH)
        except CsvError as exc:
            st.error(f"Sample CSV error: {'; '.join(exc.errors)}")
            return
    else:
        st.info("Upload a CSV file or enable the sample dataset in the sidebar.")
        return

    st.subheader("1. CSV Preview")
    st.dataframe(
        [
            {
                "clip_id": c.clip_id,
                "period_week": c.period_week,
                "reference_text": c.reference_text,
                "hypothesis_text": c.hypothesis_text,
            }
            for c in clips
        ],
        use_container_width=True,
    )

    metrics, weekly = compute_clip_metrics(clips)

    st.subheader("2. WER / CER Metrics")
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Clips", len(metrics))
    col2.metric("Mean WER", f"{sum(m.wer for m in metrics) / len(metrics):.1%}")
    col3.metric("P95 WER", f"{p95([m.wer for m in metrics]):.1%}")
    col4.metric("Number Mismatches", sum(1 for m in metrics if m.number_mismatch))

    st.markdown("**Per-Clip Metrics**")
    st.dataframe(
        [
            {
                "clip_id": m.clip_id,
                "period_week": m.period_week,
                "words": m.words,
                "errors": m.errors,
                "wer": round(m.wer, 4),
                "cer": round(m.cer, 4),
                "wer_raw": round(m.wer_raw, 4),
                "cer_raw": round(m.cer_raw, 4),
                "number_mismatch": m.number_mismatch,
            }
            for m in metrics
        ],
        use_container_width=True,
    )

    st.markdown("**Weekly WER**")
    st.dataframe(
        [
            {"period_week": week, "wer_raw": round(raw, 4), "wer": round(norm, 4)}
            for week, (raw, norm) in weekly.items()
        ],
        use_container_width=True,
    )

    st.subheader("3. Interactive Review")
    if "review_decisions" not in st.session_state:
        st.session_state["review_decisions"] = {}
    decisions: dict[tuple[str, int], dict[str, str]] = st.session_state["review_decisions"]

    state = build_deterministic_state(clips)
    for clip in clips:
        items = state[clip.clip_id]["items"]
        if not items:
            continue
        with st.expander(f"{clip.clip_id} ({clip.period_week}) — {len(items)} diff(s)", expanded=False):
            st.caption(f"Ref: {clip.reference_text}")
            st.caption(f"Hyp: {clip.hypothesis_text}")
            for item in items:
                key = (clip.clip_id, int(item["index"]))
                current = decisions.get(key, {"decision": "", "gravite_corrigee": ""})
                c1, c2, c3, c4 = st.columns([2, 2, 1.5, 1.5])
                c1.write(f"Ref: `{item['reference'] or '∅'}`")
                c2.write(f"Hyp: `{item['hypothesis'] or '∅'}`")
                dec = c3.selectbox(
                    "Decision",
                    DECISION_OPTIONS,
                    index=DECISION_OPTIONS.index(current.get("decision", "")),
                    key=f"dec_{clip.clip_id}_{item['index']}",
                )
                sev = c4.selectbox(
                    "Severity override",
                    SEVERITY_OPTIONS,
                    index=SEVERITY_OPTIONS.index(current.get("gravite_corrigee", "")),
                    key=f"sev_{clip.clip_id}_{item['index']}",
                )
                decisions[key] = {"decision": dec, "gravite_corrigee": sev}

    rows = build_review_rows(clips, state, decisions)
    _, figures = approved(clips, state, rows)
    st.info(
        f"Reviewed sentences: {figures['sentences_fully_reviewed']}/{figures['sentences_total']} | "
        f"Approved errors: {figures['approved_errors']} | "
        f"Pending: {figures['errors_waiting_for_review']}"
    )

    st.subheader("4. Export")
    exp1, exp2 = st.columns(2)
    exp1.download_button(
        "Download Review CSV",
        data=export_review_csv(rows),
        file_name="revue.csv",
        mime="text/csv",
    )
    exp2.download_button(
        "Download Power BI ZIP",
        data=export_powerbi_zip(clips, state, rows),
        file_name="powerbi_export.zip",
        mime="application/zip",
    )


if __name__ == "__main__":
    main()
