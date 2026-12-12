#!/usr/bin/env python3
"""
Query CLI for the Booth.pm Free VRM 3D Character Reference Database.

Zero external dependencies (Python 3.10+ stdlib + sqlite3).
Designed for AI agents (Antigravity, Codex, Claude Code, Cursor) and 3D artists
looking up real free VRM references, polycount budgets, formats (.blend/.fbx/.vrm),
rigs (VRM 1.0, ARKit 52, Quest, PhysBones), and preview URLs.
"""

from __future__ import annotations

import argparse
import json
import math
import re
import sqlite3
import statistics
import sys
from pathlib import Path
from typing import Any

# Ensure clean UTF-8 output on Windows terminals
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_DB = ROOT / "database" / "vrm_models.sqlite"
DEFAULT_STATS = ROOT / "database" / "stats.json"


BRIEF_STYLE_MAP = {
    "chibi_deformed": [
        r"\bchibi\b", r"\bsd\b", r"\bmini\b", r"deformed", r"cebol", r"kecil",
        r"ちび", r"デフォルメ", r"2頭身", r"3頭身",
    ],
    "low_poly_retro": [
        r"low[\s-]?poly", r"\bps1\b", r"\bps2\b", r"\bretro\b", r"voxel",
        r"ringan", r"lightweight", r"ローポリ", r"軽量",
    ],
    "kemono_furry": [
        r"\bfurry\b", r"\bkemono\b", r"anthro", r"cat\s*girl", r"neko", r"fox",
        r"wolf", r"shark", r"bunny", r"dragon", r"kucing", r"rubah", r"serigala",
        r"hiu", r"kelinci", r"ケモノ", r"獣", r"猫", r"狐", r"狼",
    ],
    "mascot_creature": [
        r"mascot", r"creature", r"monster", r"slime", r"ghost", r"plush",
        r"animal", r"maskot", r"makhluk", r"hewan", r"マスコット", r"人外",
    ],
    "mecha_scifi": [
        r"mecha", r"robot", r"cyborg", r"android", r"cyber", r"sci[\s-]?fi",
        r"armor", r"futuristic", r"メカ", r"ロボ", r"サイバー",
    ],
    "fantasy_gothic": [
        r"gothic", r"witch", r"demon", r"angel", r"elf", r"vampire", r"maid",
        r"knight", r"fantasy", r"magic", r"kimono", r"samurai", r"penyihir",
        r"iblis", r"malaikat", r"ゴシック", r"魔女", r"悪魔", r"天使", r"和風",
    ],
    "base_body": [
        r"base\s*body", r"body\s*base", r"\bbase\b", r"template", r"mannequin",
        r"anatomy", r"素体", r"anatomi",
    ],
    "male": [
        r"\bmale\b", r"\bboy\b", r"\bman\b", r"ikemen", r"shota", r"cowok",
        r"pria", r"laki", r"男性", r"男子", r"少年",
    ],
    "female": [
        r"\bfemale\b", r"\bgirl\b", r"\bwoman\b", r"bishoujo", r"cewek",
        r"wanita", r"perempuan", r"gadis", r"女性", r"少女", r"美少女",
    ],
    "anime": [
        r"\banime\b", r"cel[\s-]?shad", r"\btoon\b", r"vtuber", r"アニメ",
    ],
    "vroid_made": [r"\bvroid\b"],
}

BRIEF_FORMAT_MAP = {
    "blend": [r"\bblender\b", r"\.blend\b"],
    "fbx": [r"\bfbx\b"],
    "unitypackage": [r"\bunity\b", r"unitypackage"],
    "pmx_mmd": [r"\bmmd\b", r"\bpmx\b"],
    "vrm_direct": [r"\.vrm\b", r"direct\s*vrm"],
    "vroid": [r"\bvroid\b"],
    "psd_textures": [r"\bpsd\b", r"texture", r"tekstur"],
}

BRIEF_RIG_MAP = {
    "Quest_Android": [r"\bquest\b", r"\bandroid\b", r"\bmobile\b", r"\bhp\b"],
    "ARKit_PerfectSync": [r"\barkit\b", r"perfect\s*sync", r"face\s*track", r"52"],
    "PhysBones": [r"physbone"],
    "SpringBone": [r"springbone", r"physics", r"rambut\s*gerak"],
    "VRChat": [r"\bvrchat\b", r"\bvrc\b"],
    "VSeeFace_VTuber": [r"\bvtuber\b", r"vseeface", r"stream", r"warudo"],
}


def open_db(db_path: Path) -> sqlite3.Connection:
    if not db_path.exists():
        print(
            f"[error] Database not found at {db_path}. Run scripts/scrape_booth_vrm.py first.",
            file=sys.stderr,
        )
        raise SystemExit(1)
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    return conn


def row_to_dict(row: sqlite3.Row, include_description: bool = False) -> dict[str, Any]:
    out = {
        "id": row["id"],
        "name": row["name"],
        "url": row["url"],
        "category": row["category"],
        "shop_name": row["shop_name"],
        "shop_url": row["shop_url"],
        "published_at": row["published_at"],
        "wish_lists_count": row["wish_lists_count"],
        "price_label": row["price_label"],
        "is_fully_free": bool(row["is_fully_free"]),
        "free_tier_type": row["free_tier_type"],
        "primary_style": row["primary_style"],
        "styles": json.loads(row["styles_json"]),
        "vrm_versions": json.loads(row["vrm_versions_json"]),
        "formats": json.loads(row["formats_json"]),
        "polycount_triangles": row["polycount_triangles"],
        "material_count": row["material_count"],
        "bone_count": row["bone_count"],
        "shaders": json.loads(row["shaders_json"]),
        "rig_features": json.loads(row["rig_features_json"]),
        "creation_tools": json.loads(row["creation_tools_json"]),
        "license_flags": json.loads(row["license_flags_json"]),
        "tags": json.loads(row["tags_json"]),
        "thumbnail_url": row["thumbnail_url"],
        "image_urls": json.loads(row["image_urls_json"]),
        "free_variations": json.loads(row["free_variations_json"]),
        "paid_variations": json.loads(row["paid_variations_json"]),
        "description_excerpt": row["description_excerpt"],
    }
    if include_description:
        out["description"] = row["description"]
    return out


def md_esc(s: str) -> str:
    return s.replace("|", "\\|").replace("\n", " ").replace("\r", " ").strip()


def print_table(items: list[dict[str, Any]], show_score: bool = False) -> None:
    if not items:
        print("No matching free VRM models found.")
        return

    header = "| ID | Model | Creator | Wishes | Polys | Style | Formats | Highlights |"
    sep = "| --- | --- | --- | ---: | ---: | --- | --- | --- |"
    if show_score:
        header = "| Score " + header
        sep = "| ---: " + sep
    print(header)
    print(sep)

    for it in items:
        polys = f"{it['polycount_triangles']:,}" if it["polycount_triangles"] else "-"
        fmts = ", ".join(it["formats"][:4])
        hi: list[str] = []
        if "1.0" in it["vrm_versions"]:
            hi.append("VRM1.0")
        if "Quest_Android" in it["rig_features"]:
            hi.append("Quest")
        if "ARKit_PerfectSync" in it["rig_features"]:
            hi.append("ARKit52")
        if "PhysBones" in it["rig_features"]:
            hi.append("PhysBones")
        if "CC0" in it["license_flags"]:
            hi.append("CC0")
        elif "VN3" in it["license_flags"]:
            hi.append("VN3")
        elif "commercial_ok" in it["license_flags"]:
            hi.append("CommercialOK")
        if not it["is_fully_free"]:
            hi.append("FreeTier")

        name_s = md_esc(it["name"])[:50]
        shop_s = md_esc(it["shop_name"])[:20]
        row_str = (
            f"| `{it['id']}` | [{name_s}]({it['url']}) | {shop_s} | "
            f"{it['wish_lists_count']:,} | {polys} | `{it['primary_style']}` | "
            f"`{fmts}` | {', '.join(hi) or '-'} |"
        )
        if show_score:
            row_str = f"| {it.get('_score', 0):.1f} " + row_str
        print(row_str)


def get_local_assets(conn: sqlite3.Connection, booth_item_id: int | None = None) -> list[dict[str, Any]]:
    has_tbl = conn.execute(
        "SELECT 1 FROM sqlite_master WHERE type='table' AND name='local_assets'"
    ).fetchone()
    if not has_tbl:
        return []
    if booth_item_id is not None:
        rows = conn.execute(
            "SELECT * FROM local_assets WHERE booth_item_id = ? ORDER BY extension, file_name",
            (booth_item_id,),
        ).fetchall()
    else:
        rows = conn.execute(
            "SELECT * FROM local_assets ORDER BY source_group, file_name"
        ).fetchall()
    out: list[dict[str, Any]] = []
    for r in rows:
        d = dict(r)
        rel = d.get("rel_path") or ""
        if rel and (ROOT / rel).exists():
            d["resolved_path"] = str((ROOT / rel).resolve())
        else:
            d["resolved_path"] = d.get("abs_path") or rel
        out.append(d)
    return out


def cmd_local_assets(
    conn: sqlite3.Connection,
    ext: str | None,
    query: str | None,
    max_polys: int | None,
    limit: int,
    as_json: bool,
) -> int:
    assets = get_local_assets(conn)
    if ext:
        e = ext.lower() if ext.startswith(".") else "." + ext.lower()
        assets = [a for a in assets if (a.get("extension") or "").lower() == e]
    if query:
        terms = [t.lower() for t in query.split() if t.strip()]
        filtered = []
        for a in assets:
            hay = (
                (a.get("file_name") or "")
                + " "
                + (a.get("rel_path") or "")
                + " "
                + (a.get("meta_json") or "")
            ).lower()
            if all(t in hay for t in terms):
                filtered.append(a)
        assets = filtered
    if max_polys is not None:
        assets = [
            a
            for a in assets
            if a.get("triangle_count") is not None and a["triangle_count"] <= max_polys
        ]

    total = len(assets)
    shown = assets[:limit] if limit > 0 else assets

    if as_json:
        out = []
        for a in shown:
            meta = json.loads(a.get("meta_json") or "{}")
            a_copy = dict(a)
            a_copy["meta"] = meta
            if meta.get("materials_json"):
                a_copy["materials_json_resolved"] = str((ROOT / meta["materials_json"]).resolve())
            if meta.get("textures"):
                a_copy["texture_paths_resolved"] = [str((ROOT / t).resolve()) for t in meta["textures"]]
            if meta.get("preview"):
                a_copy["preview_resolved"] = str((ROOT / meta["preview"]).resolve())
            out.append(a_copy)
        print(json.dumps({"total": total, "shown": len(out), "assets": out}, ensure_ascii=False, indent=2))
        return 0
    if not shown:
        print("No matching local .vrm/.fbx/.blend assets found. Run `python scripts/vrm_assets.py index-local`.")
        return 0
    print(f"# Directly Accessible Local 3D Assets ({total} total, showing {len(shown)})\n")
    print("| File | Ext | Size | Tris | Bones | Mats | Tex | Height | Path |")
    print("| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |")
    for a in shown:
        meta = json.loads(a.get("meta_json") or "{}")
        mb = f"{a['file_size_bytes'] / (1024*1024):.2f} MB"
        tris = f"{a['triangle_count']:,}" if a.get("triangle_count") else "-"
        bones = str(a["humanoid_bone_count"]) if a.get("humanoid_bone_count") else "-"
        mats = str(a["material_count"]) if a.get("material_count") else "-"
        tex = str(meta.get("texture_count")) if meta.get("texture_count") is not None else "-"
        ht = f"{a['estimated_height_m']:.2f}m" if a.get("estimated_height_m") else "-"
        print(
            f"| `{a['file_name']}` | `{a['extension']}` | {mb} | "
            f"{tris} | {bones} | {mats} | {tex} | {ht} | `{a['resolved_path']}` |"
        )
    return 0


def cmd_inspect_asset(conn: sqlite3.Connection, target: str, as_json: bool) -> int:
    assets = get_local_assets(conn)
    t_low = target.lower()
    matches = [
        a
        for a in assets
        if t_low in (a.get("file_name") or "").lower()
        or t_low in (a.get("rel_path") or "").lower()
    ]
    if not matches:
        print(f"No local asset matching '{target}'.", file=sys.stderr)
        return 1
    # Prefer .fbx match if both .fbx and .vrm match
    matches.sort(key=lambda a: (0 if a["extension"] == ".fbx" else 1, len(a["file_name"])))
    a = matches[0]
    meta = json.loads(a.get("meta_json") or "{}")
    mat_detail: dict[str, Any] = {}
    if meta.get("materials_json") and (ROOT / meta["materials_json"]).exists():
        mat_detail = json.loads((ROOT / meta["materials_json"]).read_text(encoding="utf-8"))

    payload = {
        "file_name": a["file_name"],
        "extension": a["extension"],
        "resolved_path": a["resolved_path"],
        "rel_path": a["rel_path"],
        "file_size_mb": round(a["file_size_bytes"] / 1048576, 2),
        "triangle_count": a["triangle_count"],
        "vertex_count": a["vertex_count"],
        "humanoid_bone_count": a["humanoid_bone_count"],
        "material_count": a["material_count"],
        "expression_count": a["expression_count"],
        "estimated_height_m": a["estimated_height_m"],
        "materials_json_path": str((ROOT / meta["materials_json"]).resolve()) if meta.get("materials_json") else None,
        "texture_paths": [str((ROOT / t).resolve()) for t in (meta.get("textures") or [])],
        "preview_path": str((ROOT / meta["preview"]).resolve()) if meta.get("preview") else None,
        "materials_manifest": mat_detail,
    }
    if as_json:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        return 0

    print(f"# Local Asset Dossier: `{payload['file_name']}`")
    print(f"- **File Path:** `{payload['resolved_path']}` ({payload['file_size_mb']} MB)")
    print(f"- **Collection / Style:** `{meta.get('collection', a['source_group'])}` / `{meta.get('style', '-')}`")
    print(f"- **License:** {meta.get('license', '-')}")
    print(
        f"- **Specs:** Tris=`{payload['triangle_count']}` | Verts=`{payload['vertex_count']}` | "
        f"Bones=`{payload['humanoid_bone_count']}` | Materials=`{payload['material_count']}` | "
        f"Expressions=`{payload['expression_count']}` | Height=`{payload['estimated_height_m']}m`"
    )
    if payload["materials_json_path"]:
        print(f"- **Materials Manifest:** `{payload['materials_json_path']}`")
    if payload["preview_path"]:
        print(f"- **Preview Image:** `{payload['preview_path']}`")
    if payload["texture_paths"]:
        print("\n## Texture Files")
        for tp in payload["texture_paths"]:
            print(f"- `{tp}`")
    if mat_detail.get("materials"):
        print("\n## Materials")
        for m in mat_detail["materials"]:
            print(
                f"- **{m.get('name')}**: base_color=`{m.get('base_color')}`, "
                f"metallic=`{m.get('metallic')}`, roughness=`{m.get('roughness')}`, "
                f"textures={[t.get('filepath') for t in (m.get('textures') or [])]}"
            )
    return 0


def cmd_inspect(conn: sqlite3.Connection, item_id: int, as_json: bool) -> int:
    row = conn.execute("SELECT * FROM items WHERE id = ?", (item_id,)).fetchone()
    if not row:
        print(f"Item ID {item_id} not found in database.", file=sys.stderr)
        return 1

    it = row_to_dict(row, include_description=True)
    local_files = get_local_assets(conn, booth_item_id=item_id)
    it["local_assets"] = local_files
    if as_json:
        print(json.dumps(it, ensure_ascii=False, indent=2))
        return 0

    print(f"# [{it['id']}] {it['name']}")
    print(f"- **Booth URL:** {it['url']}")
    print(f"- **Creator:** {it['shop_name']} ({it['shop_url']})")
    print(f"- **Wishlists:** {it['wish_lists_count']:,} | **Published:** {it['published_at']}")
    print(f"- **Free Tier:** `{it['free_tier_type']}` (fully_free={it['is_fully_free']})")
    print(f"- **Primary Style:** `{it['primary_style']}` | **All Styles:** {', '.join(it['styles'])}")
    print(f"- **VRM Versions:** {', '.join(it['vrm_versions'])}")
    print(f"- **Formats:** {', '.join(it['formats'])}")
    print(
        f"- **Specs:** Polys=`{it['polycount_triangles'] or 'N/A'}` | "
        f"Materials=`{it['material_count'] or 'N/A'}` | Bones=`{it['bone_count'] or 'N/A'}`"
    )
    print(f"- **Shaders:** {', '.join(it['shaders']) or 'Unspecified'}")
    print(f"- **Rig / Platform:** {', '.join(it['rig_features']) or 'Unspecified'}")
    print(f"- **Tools:** {', '.join(it['creation_tools']) or 'Unspecified'}")
    print(f"- **License Signals:** {', '.join(it['license_flags']) or 'Check Booth page'}")
    print(f"- **Tags:** {', '.join(it['tags'])}")

    if local_files:
        print("\n## Locally Available 3D Files (Ready to Open Directly)")
        for lf in local_files:
            print(f"- `{lf['file_name']}` ({lf['extension']}) -> `{lf['resolved_path']}`")
    else:
        print("\n## Direct Access Helpers")
        print(f"- Download public preview images (no login): `python scripts/vrm_assets.py fetch-previews {item_id}`")
        print(f"- Download Booth files (requires your `BOOTH_COOKIE` or manual download into `assets/local/booth_{item_id}/`): `python scripts/vrm_assets.py fetch-booth {item_id}`")
        print("- Or open bundled open-licensed `.vrm`/`.fbx` samples immediately: `python scripts/query_vrm.py --local-assets`")

    print("\n## Free Downloadable Variations")
    for fv in it["free_variations"]:
        print(f"- **{fv['name']}** (0 JPY)")
        for f in fv.get("files") or []:
            print(f"  - `{f['name']}` ({f['size']}) — {f['url']}")

    if it["paid_variations"]:
        print("\n## Optional Paid / Tip Variations")
        for pv in it["paid_variations"]:
            print(f"- {pv['name'] or 'Paid tier'}: {pv['price']:,} JPY")

    print("\n## Preview Reference Images")
    for idx, img in enumerate(it["image_urls"][:8], 1):
        print(f"{idx}. {img}")

    print("\n## Creator Description")
    print(it["description"][:2500])
    if len(it["description"]) > 2500:
        print("\n...[truncated; pass --json for full description]")
    return 0


def cmd_stats(as_json: bool) -> int:
    if not DEFAULT_STATS.exists():
        print(f"[error] Stats file not found at {DEFAULT_STATS}", file=sys.stderr)
        return 1
    stats = json.loads(DEFAULT_STATS.read_text(encoding="utf-8"))
    if as_json:
        print(json.dumps(stats, ensure_ascii=False, indent=2))
        return 0

    print(f"# Booth Free VRM Catalog Stats ({stats['scraped_at_utc']})")
    print(f"- Total models: **{stats['total_items']:,}** (fully free: **{stats['fully_free_count']:,}**)")
    ov = stats.get("polycount_overall") or {}
    if ov.get("count"):
        print(
            f"- Polycount benchmark ({ov['count']} samples): "
            f"min={ov['min']:,} | P25={ov['p25']:,} | median={ov['median']:,} | P75={ov['p75']:,} | P90={ov['p90']:,}"
        )
    print("\n## Top Styles")
    for k, v in list(stats["style_tag_counts"].items())[:12]:
        print(f"- `{k}`: {v:,}")
    print("\n## Formats")
    for k, v in stats["format_counts"].items():
        print(f"- `{k}`: {v:,}")
    print("\n## Rig & Platform Capabilities")
    for k, v in stats["rig_feature_counts"].items():
        print(f"- `{k}`: {v:,}")
    return 0


def cmd_brief(conn: sqlite3.Connection, brief: str, limit: int, as_json: bool) -> int:
    b_low = brief.lower()
    want_styles = [
        st for st, pats in BRIEF_STYLE_MAP.items() if any(re.search(p, b_low) for p in pats)
    ]
    want_formats = [
        fm for fm, pats in BRIEF_FORMAT_MAP.items() if any(re.search(p, b_low) for p in pats)
    ]
    want_rigs = [
        rg for rg, pats in BRIEF_RIG_MAP.items() if any(re.search(p, b_low) for p in pats)
    ]
    want_vrm1 = bool(re.search(r"vrm\s*1(?:\.0)?\b", b_low))
    want_cc0 = bool(re.search(r"\bcc0\b|commercial|komersial", b_low))
    exclude_vroid = bool(re.search(r"scratch|blender|non[\s-]?vroid|ps1|ps2|low[\s-]?poly", b_low)) and "vroid_made" not in want_styles

    # Extract meaningful tokens for text matching
    stop = {
        "buat", "karakter", "character", "model", "3d", "vrm", "free", "yang",
        "untuk", "dengan", "gaya", "style", "make", "create", "with", "for",
        "the", "and", "dari", "refrensi", "referensi", "reference", "avatar",
    }
    tokens = [
        t for t in re.findall(r"[a-zA-Z0-9\u3040-\u30ff\u4e00-\u9fff]{2,}", b_low)
        if t not in stop
    ]

    rows = conn.execute("SELECT * FROM items").fetchall()
    scored: list[dict[str, Any]] = []
    matched_polys: list[int] = []

    for row in rows:
        it = row_to_dict(row)
        styles = set(it["styles"])
        fmts = set(it["formats"])
        rigs = set(it["rig_features"])
        lics = set(it["license_flags"])
        vrm_vs = set(it["vrm_versions"])

        score = 0.0
        for st in want_styles:
            if st in styles:
                score += 6.0 if it["primary_style"] == st else 4.5
        for fm in want_formats:
            if fm in fmts:
                score += 4.0
        for rg in want_rigs:
            if rg in rigs:
                score += 3.5
        if want_vrm1 and "1.0" in vrm_vs:
            score += 4.5
        if want_cc0 and ("CC0" in lics or "commercial_ok" in lics or "MIT" in lics):
            score += 3.5
        if exclude_vroid and "vroid_made" in styles:
            score -= 2.5

        haystack = (
            it["name"] + " " + " ".join(it["tags"]) + " " + it["description_excerpt"]
        ).lower()
        for tok in tokens:
            if tok in haystack:
                score += 2.2

        # Bonus for fully free & rich technical metadata
        if it["is_fully_free"]:
            score += 1.0
        if it["polycount_triangles"] is not None:
            score += 0.8
        # Popularity tiebreaker (gentle log scale so niche exact matches still win)
        score += min(math.log10(max(it["wish_lists_count"], 1) + 1) * 1.1, 4.5)

        if score > 4.0 or (not want_styles and not want_formats and not want_rigs and not tokens):
            it["_score"] = round(score, 2)
            scored.append(it)
            if it["polycount_triangles"] is not None and score >= 8.0:
                matched_polys.append(it["polycount_triangles"])

    scored.sort(key=lambda x: (-x["_score"], -x["wish_lists_count"]))
    top = scored[:limit]

    budget = None
    poly_pool = matched_polys or [
        x["polycount_triangles"] for x in top if x["polycount_triangles"] is not None
    ]
    if poly_pool:
        sv = sorted(poly_pool)
        budget = {
            "samples": len(sv),
            "min": sv[0],
            "median": int(round(statistics.median(sv))),
            "max": sv[-1],
        }

    if as_json:
        print(
            json.dumps(
                {
                    "brief": brief,
                    "detected": {
                        "styles": want_styles,
                        "formats": want_formats,
                        "rig_features": want_rigs,
                        "vrm1": want_vrm1,
                        "commercial_or_cc0": want_cc0,
                        "tokens": tokens,
                    },
                    "recommended_polycount_budget": budget,
                    "matches": top,
                },
                ensure_ascii=False,
                indent=2,
            )
        )
        return 0

    print(f"# Brief Reference Match: \"{brief}\"")
    print(
        f"- **Detected traits:** styles=`{want_styles or ['any']}`, "
        f"formats=`{want_formats or ['any']}`, rigs=`{want_rigs or ['any']}`"
    )
    if budget:
        print(
            f"- **Empirical polycount budget from matching models** ({budget['samples']} samples): "
            f"min `{budget['min']:,}` | **median `{budget['median']:,}`** | max `{budget['max']:,}` tris"
        )
    print("")
    print_table(top, show_score=True)

    # Also suggest directly accessible local .vrm/.fbx files matching the brief
    local_assets = get_local_assets(conn)
    if local_assets:
        pref_ext = ".fbx" if ("fbx" in want_formats) else ".vrm"
        picked = []
        for a in local_assets:
            fn = a["file_name"].lower()
            s = 0
            if a["extension"] == pref_ext:
                s += 2
            if "low_poly_retro" in want_styles and "cryptovoxels" in fn:
                s += 5
            if "male" in want_styles and "masc" in fn:
                s += 5
            if ("female" in want_styles or "anime" in want_styles) and ("fem" in fn or "constraint" in fn):
                s += 4
            if want_vrm1 and ("vrm1" in fn or "seed-san" in fn):
                s += 5
            if "mascot_creature" in want_styles and "seed-san" in fn:
                s += 4
            picked.append((s, a))
        picked.sort(key=lambda x: (-x[0], x[1]["file_name"]))
        print("\n## Directly Accessible Local `.vrm` / `.fbx` Files (Ready to Open Now)")
        for _sc, a in picked[:4]:
            tris = f"{a['triangle_count']:,} tris" if a.get("triangle_count") else a["extension"]
            print(f"- `{a['file_name']}` ({tris}) -> `{a['resolved_path']}`")
    return 0


def cmd_search(conn: sqlite3.Connection, args: argparse.Namespace) -> int:
    where: list[str] = []
    params: list[Any] = []

    if args.q:
        terms = [t.strip() for t in args.q.split() if t.strip()]
        for term in terms:
            like = f"%{term}%"
            where.append(
                "(items.name LIKE ? OR items.tags_json LIKE ? OR items.description LIKE ? OR items.shop_name LIKE ?)"
            )
            params.extend([like, like, like, like])

    if args.style:
        where.append(
            "items.id IN (SELECT item_id FROM item_styles WHERE style = ?)"
        )
        params.append(args.style)

    if args.tag:
        where.append(
            "items.id IN (SELECT item_id FROM item_tags WHERE tag_lower LIKE ?)"
        )
        params.append(f"%{args.tag.lower()}%")

    if args.format:
        where.append("items.formats_json LIKE ?")
        params.append(f'%"{args.format}"%')

    if args.vrm:
        where.append("items.vrm_versions_json LIKE ?")
        params.append(f'%"{args.vrm}"%')

    if args.shader:
        where.append("LOWER(items.shaders_json) LIKE ?")
        params.append(f"%{args.shader.lower()}%")

    if args.rig:
        where.append("LOWER(items.rig_features_json) LIKE ?")
        params.append(f"%{args.rig.lower()}%")

    if args.license:
        where.append("LOWER(items.license_flags_json) LIKE ?")
        params.append(f"%{args.license.lower()}%")

    if args.fully_free:
        where.append("items.is_fully_free = 1")

    if args.exclude_vroid:
        where.append("items.is_vroid = 0")

    if args.min_polys is not None:
        where.append("items.polycount_triangles IS NOT NULL AND items.polycount_triangles >= ?")
        params.append(args.min_polys)

    if args.max_polys is not None:
        where.append("items.polycount_triangles IS NOT NULL AND items.polycount_triangles <= ?")
        params.append(args.max_polys)

    sort_map = {
        "wishes": "items.wish_lists_count DESC, items.id DESC",
        "newest": "items.published_at DESC, items.wish_lists_count DESC",
        "polys_asc": "CASE WHEN items.polycount_triangles IS NULL THEN 1 ELSE 0 END, items.polycount_triangles ASC, items.wish_lists_count DESC",
        "polys_desc": "CASE WHEN items.polycount_triangles IS NULL THEN 1 ELSE 0 END, items.polycount_triangles DESC, items.wish_lists_count DESC",
    }
    order_by = sort_map.get(args.sort, sort_map["wishes"])

    sql = "SELECT items.* FROM items"
    if where:
        sql += " WHERE " + " AND ".join(where)
    sql += f" ORDER BY {order_by} LIMIT ?"
    params.append(args.limit)

    rows = conn.execute(sql, params).fetchall()
    items = [row_to_dict(r) for r in rows]

    if args.json:
        print(json.dumps(items, ensure_ascii=False, indent=2))
        return 0

    total_sql = "SELECT COUNT(*) FROM items" + (" WHERE " + " AND ".join(where) if where else "")
    total_matches = conn.execute(total_sql, params[:-1]).fetchone()[0]
    print(f"Found **{total_matches:,}** matching models (showing top {len(items)}):\n")
    print_table(items)
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Query the Booth.pm Free VRM 3D Character Reference Database."
    )
    parser.add_argument("--db", type=Path, default=DEFAULT_DB, help="Path to SQLite DB")
    parser.add_argument("--inspect", type=int, metavar="ITEM_ID", help="Show full dossier for one Booth item ID")
    parser.add_argument("--brief", type=str, help="Natural-language 3D character brief matcher")
    parser.add_argument("--stats", action="store_true", help="Show catalog statistics & polycount budgets")
    parser.add_argument("--local-assets", action="store_true", help="List directly accessible local .vrm/.fbx/.blend files (supports --ext, --q, --max-polys, --limit)")
    parser.add_argument("--inspect-asset", type=str, metavar="NAME", help="Inspect full materials.json, texture paths, and specs for a local .fbx/.vrm asset")
    parser.add_argument("--ext", type=str, help="Extension filter for --local-assets (e.g. vrm, fbx, blend)")

    parser.add_argument("--q", type=str, help="Keyword search (EN/JP/ID)")
    parser.add_argument(
        "--style",
        type=str,
        help="Style archetype (anime, chibi_deformed, low_poly_retro, kemono_furry, male, female, mecha_scifi, fantasy_gothic, mascot_creature, base_body, vroid_made)",
    )
    parser.add_argument("--tag", type=str, help="Filter by Booth tag substring")
    parser.add_argument(
        "--format",
        type=str,
        help="Included format (vrm, vrm_direct, blend, fbx, unitypackage, vroid, pmx_mmd, glb_gltf, psd_textures)",
    )
    parser.add_argument("--vrm", type=str, help="VRM version (1.0, 0.x)")
    parser.add_argument("--shader", type=str, help="Shader filter (MToon, lilToon, UTS, Poiyomi)")
    parser.add_argument(
        "--rig",
        type=str,
        help="Rig/platform feature (PhysBones, SpringBone, Quest_Android, ARKit_PerfectSync, VRChat, FBT, VSeeFace_VTuber, MMD)",
    )
    parser.add_argument(
        "--license",
        type=str,
        help="License signal (CC0, VN3, MIT, commercial_ok, modify_ok, vtuber_stream_ok)",
    )
    parser.add_argument("--fully-free", action="store_true", help="Only fully free models (exclude demo/lite tiers)")
    parser.add_argument("--exclude-vroid", action="store_true", help="Exclude VRoid-made models (scratch-built focus)")
    parser.add_argument("--min-polys", type=int, help="Minimum parsed triangle count")
    parser.add_argument("--max-polys", type=int, help="Maximum parsed triangle count")
    parser.add_argument(
        "--sort",
        choices=["wishes", "newest", "polys_asc", "polys_desc"],
        default="wishes",
        help="Sort order",
    )
    parser.add_argument("--limit", type=int, default=15, help="Max results to return")
    parser.add_argument("--json", action="store_true", help="Output JSON instead of Markdown")

    args = parser.parse_args()

    if args.stats:
        return cmd_stats(args.json)

    conn = open_db(args.db)
    try:
        if args.inspect_asset:
            return cmd_inspect_asset(conn, args.inspect_asset, args.json)
        if args.local_assets:
            return cmd_local_assets(conn, args.ext, args.q, args.max_polys, args.limit, args.json)
        if args.inspect is not None:
            return cmd_inspect(conn, args.inspect, args.json)
        if args.brief:
            return cmd_brief(conn, args.brief, args.limit, args.json)
        return cmd_search(conn, args)
    finally:
        conn.close()


if __name__ == "__main__":
    raise SystemExit(main())
