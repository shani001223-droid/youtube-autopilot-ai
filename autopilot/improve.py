"""Close the loop: analytics -> which traits retain best -> bias the next video (explore/exploit)."""
import statistics
import math


def valid_records(records):
    """One latest, usable retention observation per video; exclude demos."""
    unique = {}
    for i, r in enumerate(records):
        if r.get('demo'):
            continue
        key = r.get('video_id') or r.get('id') or ('row', i)
        if key not in unique or str(r.get('collected_on') or '') >= str(unique[key].get('collected_on') or ''):
            unique[key] = r
    return [r for r in unique.values() if isinstance(r.get('avg_view_pct'), (int, float))
            and not isinstance(r['avg_view_pct'], bool) and math.isfinite(r['avg_view_pct'])
            and r['avg_view_pct'] >= 0 and (r.get('views') is None or r['views'] > 0)]



def rank_traits(records, trait, min_samples=3):
    groups = {}
    for r in valid_records(records):
        v, pct = (r.get("variety") or {}).get(trait), r.get("avg_view_pct")
        if v and pct is not None: groups.setdefault(v, []).append(pct)
    rows = [{"value": k, "n": len(v), "mean_view_pct": round(statistics.mean(v), 2)} for k, v in groups.items() if len(v) >= min_samples]
    return sorted(rows, key=lambda x: -x["mean_view_pct"])


def build_insights(records):
    return {"subgenre": rank_traits(records, "subgenre"), "structure": rank_traits(records, "structure"),
            "visual_style": rank_traits(records, "visual_style"), "samples": len(valid_records(records))}


def pick_trait(options, insights, trait, rng, epsilon=0.3):
    ranked = [r["value"] for r in (insights or {}).get(trait, []) if r["value"] in options]
    if ranked and rng.random() >= epsilon: return ranked[0]
    return rng.choice(options)


def pick_subgenre(subgenres, insights, rng, epsilon=0.3):
    return pick_trait(subgenres, insights, "subgenre", rng, epsilon)
