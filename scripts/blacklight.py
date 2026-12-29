"""Rebuild the government website tables from saved Blacklight scans."""

import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
SOURCES = {
    "us": ("us_gov_domain_list.csv", "Domain name", "us_blacklight_json"),
    "in": ("in_gov_domain_list.csv", "url", "in_blacklight_json"),
    "gdir": ("combined_tsv_data.tsv", "Website", "blacklight_json"),
    "cc": ("common_crawl_sample.csv", "url", "cc_blacklight_json"),
}
# Blacklight reports counts for the first two cards and flags for the rest.
COUNTS = {"ddg_join_ads", "cookies"}
CARDS = {
    "ddg_join_ads": ("ddg_join_ads", "Ad Trackers"),
    "cookies": ("third_party_cookies", "Third-Party Cookies"),
    "fb_pixel_events": ("fb_pixel", "Facebook Pixel"),
    "ga": ("google_analytics_remarketing", "Google Analytics Remarketing"),
    "key_logging": ("key_logging", "Keylogging"),
    "session_recorders": ("session_recording", "Session Recording"),
    "canvas_fingerprinters": ("canvas_fingerprinting", "Canvas Fingerprinting"),
}
LABELS = dict(CARDS.values())


def scan_key(urls):
    """Match bare domains to either scheme and follow the spider's case handling."""
    return (
        urls.str.strip()
        .str.lower()
        .str.replace(r"^https?://", "", regex=True)
        .str.rstrip("/")
    )


def read_scan(path):
    """Keep the requested address even if the browser later redirected."""
    with path.open(encoding="utf-8") as stream:
        scan = json.load(stream)
    if scan.get("status") != "success":
        return None
    row = {"filename": path.stem, "requested_url": scan.get("uri_ins")}
    if not isinstance(row["requested_url"], str) or not row["requested_url"].strip():
        raise ValueError(f"{path}: missing requested URL")
    groups = scan.get("groups")
    if not groups:
        raise ValueError(f"{path}: missing results on successful scan")
    for card in groups[0]["cards"]:
        kind = card["cardType"]
        if kind not in CARDS:
            continue
        name, _ = CARDS[kind]
        if kind in COUNTS:
            value = card.get("bigNumber")
            valid = type(value) is int and value >= 0
        else:
            value = card.get("testEventsFound")
            valid = isinstance(value, bool)
        if name in row or not valid:
            raise ValueError(f"{path}: duplicate or invalid {kind}")
        row[name] = int(value)
    if missing := LABELS.keys() - row.keys():
        raise ValueError(f"{path}: missing {sorted(missing)}")
    return row


def load_source(source, data=ROOT / "data"):
    """Count each completed scan once, retaining the first listing per key."""
    file, column, folder = SOURCES[source]
    listing = pd.read_csv(
        data / file, sep="\t" if file.endswith(".tsv") else ",", keep_default_na=False
    ).rename(
        columns={
            column: "listed_url",
            "source_file": "country",
            "filename": "crawl_filename",
        }
    )
    listing["key"] = scan_key(listing.listed_url)
    listing = listing.loc[listing.key != ""]
    if "country" in listing and listing.groupby("key").country.nunique().gt(1).any():
        raise ValueError(f"{source}: conflicting countries for a requested address")
    listing = listing.drop_duplicates("key")
    paths = sorted((data / folder).glob("*.json"))
    rows = [row for path in paths if (row := read_scan(path)) is not None]
    if not rows:
        raise ValueError(f"{source}: no successful scans under {data / folder}")
    scans = pd.DataFrame(rows)
    scans["key"] = scan_key(scans.requested_url)
    matched = scans.merge(listing, on="key", how="inner", validate="one_to_one")
    coverage = {
        "listed_keys": len(listing),
        "files": len(paths),
        "successful": len(scans),
        "matched": len(matched),
    }
    if len(scans) != len(matched):
        raise ValueError(f"{source}: unlinked successful scans, {coverage}")
    return matched, coverage


def summarize(scans):
    """Calculate the original descriptive statistics and applicable thresholds."""
    values = scans[list(LABELS)]
    table = values.describe(percentiles=[0.25, 0.5, 0.75, 0.9]).T.drop(columns="count")
    table = table.apply(lambda col: col.map("{:,.1f}".format))
    for cutoff in (1, 2):
        rates = (values >= cutoff).mean().mul(100).round(1)
        table[f">={cutoff}"] = rates.map("{:.1f}%".format)
    for kind, (name, _) in CARDS.items():
        if kind not in COUNTS:
            table.at[name, ">=2"] = "--"
    return table.rename(index=LABELS)


def write_table(scans, path):
    table = summarize(scans)
    rows = [
        " & ".join(row).replace("%", r"\%") + r" \\"
        for row in table.itertuples(name=None)
    ]
    path.write_text("\n".join(rows), encoding="utf-8")


def build(data=ROOT / "data", tables=ROOT / "tables"):
    """Validate every source before writing the four overall and country tables."""
    samples = {}
    coverage = {}
    for source in SOURCES:
        samples[source], coverage[source] = load_source(source, data)
    tables.mkdir(parents=True, exist_ok=True)
    for name, frame in samples.items():
        write_table(frame, tables / f"bl_summ_{name}_domains.tex")
    for country, frame in samples["gdir"].groupby("country"):
        write_table(frame, tables / f"bl_summ_gdir_{country}_domains.tex")
    return samples, pd.DataFrame(coverage).T


if __name__ == "__main__":
    _, coverage = build()
    print(coverage)
