#!/usr/bin/env python3
"""
Booth.pm Free VRM 3D Character Catalog Scraper & Database Builder.

Zero external dependencies (Python 3.10+ stdlib only).
Scrapes Booth.pm public 3D Characters listings for free VRM models, fetches
per-item JSON metadata, parses 3D technical specs (polycount, VRM version,
formats, shaders, rig features, style archetypes, license signals), and builds:

  - database/vrm_models.jsonl   (portable line-delimited JSON)
  - database/vrm_models.sqlite  (SQLite + FTS5 full-text search index)
  - database/stats.json         (aggregate catalog statistics & budgets)
  - references/catalog-summary.md
  - references/top-picks-by-style.md
"""

from __future__ import annotations

import argparse
import concurrent.futures
import json
import math
import re
import sqlite3
import statistics
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/131.0.0.0 Safari/537.36"
)

SEARCH_SOURCES = [
    (
        "3d_chars_tag_vrm",
        "https://booth.pm/en/browse/3D%20Characters?adult=omit&max_price=0&tags%5B%5D=VRM&sort=popular",
    ),
    (
        "3d_chars_query_vrm",
        "https://booth.pm/en/browse/3D%20Characters?adult=omit&max_price=0&q=VRM&sort=popular",
    ),
    (
        "3d_chars_tag_vrm1",
        "https://booth.pm/en/browse/3D%20Characters?adult=omit&max_price=0&tags%5B%5D=VRM1.0&sort=popular",
    ),
    (
        "3d_chars_tag_vrm_model_jp",
        "https://booth.pm/en/browse/3D%20Characters?adult=omit&max_price=0&tags%5B%5D=VRM%E3%83%A2%E3%83%87%E3%83%AB&sort=popular",
    ),
]

TIP_VARIATION_RE = re.compile(
    r"(応援|支援|投げ銭|寄付|カンパ|お気持ち|チップ|boost|tip|donat|support|coffee)",
    re.I,
)

TRIAL_VARIATION_RE = re.compile(
    r"(試着|体験|サンプル|お試し|demo|trial|sample|lite|light|free\s*ver|無料版)",
    re.I,
)


def http_get(url: str, timeout: int = 20, retries: int = 3) -> str | None:
    """Polite HTTP GET with exponential backoff for transient errors / 429."""
    last_err: Exception | None = None
    for attempt in range(retries):
        req = urllib.request.Request(
            url,
            headers={
                "User-Agent": USER_AGENT,
                "Accept-Language": "en-US,en;q=0.9,ja;q=0.8",
            },
        )
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return resp.read().decode("utf-8", errors="replace")
        except urllib.error.HTTPError as e:
            last_err = e
            if e.code in (404, 410, 403):
                return None
            wait = (1.5 ** attempt) * (2.5 if e.code == 429 else 1.0)
            time.sleep(wait)
        except Exception as e:
            last_err = e
            time.sleep(1.2 * (attempt + 1))
    print(f"[warn] failed GET {url}: {last_err}", file=sys.stderr)
    return None


def collect_item_ids(max_pages_per_source: int = 25) -> dict[int, list[str]]:
    """Crawl Booth browse pagination pages and return {item_id: [source_names]}."""
    found: dict[int, list[str]] = defaultdict(list)

    for source_name, base_url in SEARCH_SOURCES:
        page = 1
        max_page = 1
        source_count = 0
        while page <= min(max_page, max_pages_per_source):
            url = f"{base_url}&page={page}" if page > 1 else base_url
            html = http_get(url)
            if not html:
                break
            ids = list(dict.fromkeys(re.findall(r'data-product-id="(\d+)"', html)))
            if not ids:
                break
            for sid in ids:
                iid = int(sid)
                if source_name not in found[iid]:
                    found[iid].append(source_name)
                source_count += 1
            pages = [int(p) for p in re.findall(r"(?:[?&]|&amp;)page=(\d+)", html)]
            if pages:
                max_page = max(max_page, max(pages))
            if page == 1:
                print(
                    f"[crawl] {source_name}: page 1 -> {len(ids)} items, detected {max_page} pages",
                    flush=True,
                )
            page += 1
            time.sleep(0.25)
        print(
            f"[crawl] {source_name}: collected {source_count} listings across {page - 1} pages",
            flush=True,
        )

    print(f"[crawl] total unique candidate item IDs: {len(found)}", flush=True)
    return dict(found)


def parse_polycount(text: str) -> int | None:
    """Extract triangle/polygon count from JP/EN descriptions safely."""
    if not text:
        return None

    # Normalize full-width digits and commas
    trans = str.maketrans("０１２３４５６７８９，．", "0123456789,.")
    norm = text.translate(trans)

    patterns = [
        # Japanese "約2.5万ポリゴン" / "3万△"
        (r"(?:ポリゴン数?|ポリ数|三角面数?|トライアングル|polygons?|triangles?|tris)\s*[:：=＝約~～]?\s*(\d+(?:\.\d+)?)\s*万", 10000),
        (r"△\s*約?\s*(\d+(?:\.\d+)?)\s*万", 10000),
        # Japanese / English "ポリゴン数: 18,500" or "Triangles: 24,120" or "△18,500"
        (r"(?:ポリゴン数?|ポリ数|三角面数?|トライアングル数?|polygons?|triangles?|tris)\s*[:：=＝約~～]?\s*△?\s*(\d{1,3}(?:,\d{3})+|\d{3,6})(?:\s*(?:k|K))?", 1),
        (r"△\s*約?\s*(\d{1,3}(?:,\d{3})+|\d{3,6})", 1),
        (r"(\d{1,3}(?:,\d{3})+|\d{3,6})\s*(?:ポリゴン|ポリ|三角ポリゴン|三角面|tris\b|triangles?\b|polygons?\b)", 1),
        (r"(\d+(?:\.\d+)?)\s*[kK]\s*(?:tris\b|triangles?\b|polys?\b|polygons?\b)", 1000),
    ]

    candidates: list[int] = []
    for pat, mult in patterns:
        for m in re.finditer(pat, norm, re.I):
            raw_num = m.group(1).replace(",", "")
            try:
                val = float(raw_num)
            except ValueError:
                continue
            # Handle trailing k if matched in pattern 3
            span_txt = m.group(0).lower()
            eff_mult = 1000 if (mult == 1 and re.search(r"\d\s*k\b", span_txt)) else mult
            n = int(round(val * eff_mult))
            if 200 <= n <= 350000:
                candidates.append(n)

    if not candidates:
        return None
    # Prefer the first plausible value (usually full avatar triangle count)
    return candidates[0]


def parse_small_count(text: str, patterns: list[str], lo: int, hi: int) -> int | None:
    if not text:
        return None
    trans = str.maketrans("０１２３４５６７８９，", "0123456789,")
    norm = text.translate(trans)
    for pat in patterns:
        m = re.search(pat, norm, re.I)
        if m:
            try:
                val = int(m.group(1).replace(",", ""))
                if lo <= val <= hi:
                    return val
            except ValueError:
                pass
    return None


def detect_vrm_versions(blob: str, tags_lower: set[str]) -> list[str]:
    versions: list[str] = []
    if re.search(r"vrm\s*1(?:\.0)?\b|vrm1\.0|vrm1_0|univrm\s*1", blob, re.I) or "vrm1.0" in tags_lower:
        versions.append("1.0")
    if re.search(r"vrm\s*0(?:\.\d+)?\b|vrm0\.x|vrm0\.0|univrm\s*0\.", blob, re.I) or "vrm0.0" in tags_lower:
        versions.append("0.x")
    if not versions:
        versions.append("unspecified")
    return versions


def detect_formats(blob: str, tags_lower: set[str], filenames: list[str]) -> list[str]:
    fmts: set[str] = set()
    fblob = " ".join(filenames).lower()
    if ".vrm" in fblob:
        fmts.add("vrm_direct")
        fmts.add("vrm")
    if "vrm" in blob.lower() or "vrm" in tags_lower:
        fmts.add("vrm")
    if ".blend" in fblob or re.search(r"\bblender\b|\.blend\b", blob, re.I) or "blender" in tags_lower:
        fmts.add("blend")
    if ".fbx" in fblob or re.search(r"\bfbx\b", blob, re.I) or "fbx" in tags_lower:
        fmts.add("fbx")
    if ".unitypackage" in fblob or re.search(r"unitypackage|unity\s*package|unityプロジェクト", blob, re.I):
        fmts.add("unitypackage")
    if ".vroid" in fblob or re.search(r"\.vroid\b|vroid\s*studio|vroid製", blob, re.I) or "vroid" in tags_lower:
        fmts.add("vroid")
    if ".pmx" in fblob or ".pmd" in fblob or re.search(r"\b(pmx|pmd|mmd)\b", blob, re.I) or "mmd" in tags_lower:
        fmts.add("pmx_mmd")
    if ".glb" in fblob or ".gltf" in fblob or re.search(r"\b(glb|gltf)\b", blob, re.I):
        fmts.add("glb_gltf")
    if ".obj" in fblob or re.search(r"\.obj\b", blob, re.I):
        fmts.add("obj")
    if ".psd" in fblob or ".clip" in fblob or re.search(r"\b(psd|clip)\b|テクスチャ改変|uv展開図", blob, re.I):
        fmts.add("psd_textures")
    return sorted(fmts)


def detect_shaders(blob: str, tags_lower: set[str]) -> list[str]:
    checks = [
        ("MToon", r"\bmtoon\b|vrm/mtoon"),
        ("lilToon", r"\bliltoon\b|リル(?:トゥーン|ツーン)"),
        ("UTS", r"\buts\b|uts2|unity-?chan\s*toon|ユニティちゃんトゥーン"),
        ("Poiyomi", r"\bpoiyomi\b"),
        ("Arktoon", r"\barktoon\b"),
        ("Standard/PBR", r"\bstandard\s*shader\b|\bpbr\b|urp\s*lit"),
        ("Unlit", r"\bunlit\b|vrm/unlit|vrchat/mobile/toon\s*lit"),
    ]
    out = [name for name, pat in checks if re.search(pat, blob, re.I)]
    return out


def detect_rig_features(blob: str, tags_lower: set[str]) -> list[str]:
    # Strip explicit Japanese negation phrases like "PhysBone非対応" / "Quest非対応"
    cleaned = re.sub(
        r"(?:physbones?|springbones?|dynamicbones?|quest|android|arkit|パーフェクトシンク|フルトラ|fbt|mmd|cluster|vrchat|vrc)\s*(?:非対応|未対応|不可)",
        "",
        blob,
        flags=re.I,
    )
    checks = [
        ("Humanoid", r"\bhumanoid\b|ヒューマノイド|人型ボーン"),
        ("PhysBones", r"\bphysbones?\b|フィズボーン"),
        ("SpringBone", r"\bspringbones?\b|スプリングボーン|揺れもの|揺れ物"),
        ("DynamicBone", r"\bdynamicbones?\b|ダイナミックボーン"),
        ("VRChat", r"\bvrchat\b|\bvrc\b|avatar\s*3\.0|アバター3\.0|avatars\s*3\.0"),
        ("Quest_Android", r"\bquest\b|quest対応|android対応|quest\s*compatible|mobile\s*ready"),
        ("ARKit_PerfectSync", r"\barkit\b|perfect\s*sync|パーフェクトシンク|52\s*(?:blendshapes?|シェイプ|表情)"),
        ("LipSync", r"lip\s*sync|リップシンク|あいうえお|viseme"),
        ("EyeTracking", r"eye\s*track|アイトラッキング|まばたき|視線追従|\bblink\b"),
        ("FBT", r"\bfbt\b|full\s*body\s*track|フルトラ"),
        ("Cluster", r"\bcluster\b|クラスター"),
        ("VSeeFace_VTuber", r"vseeface|vtuber|vチューバー|配信|ブイチューバー|vroid\s*hub|animaze|luppet|3tene|vmagicmirror|warudo"),
        ("MMD", r"\bmmd\b|mikumikudance|\bpmx\b|\bpmd\b"),
    ]
    out = []
    for name, pat in checks:
        if re.search(pat, cleaned, re.I) or name.lower() in tags_lower:
            out.append(name)
    return out


def detect_tools(blob: str, tags_lower: set[str]) -> list[str]:
    checks = [
        ("VRoid Studio", r"\bvroid\b"),
        ("Blender", r"\bblender\b|\.blend\b"),
        ("Unity", r"\bunity\b|unitypackage"),
        ("Maya", r"\bmaya\b"),
        ("ZBrush", r"\bzbrush\b"),
        ("Substance Painter", r"substance\s*painter|サブスタンス"),
        ("Metasequoia", r"metasequoia|メタセコイア"),
        ("VRM Posing/UniVRM", r"\bunivrm\b"),
    ]
    return [name for name, pat in checks if re.search(pat, blob, re.I)]


def detect_styles(
    name: str, blob: str, tags_lower: set[str], polycount: int | None
) -> tuple[list[str], str]:
    styles: list[str] = []
    header_blob = name + " " + " ".join(tags_lower)

    def hit(pat: str, tag_hits: set[str] | None = None, text: str = blob) -> bool:
        if tag_hits and (tags_lower & tag_hits):
            return True
        return bool(re.search(pat, text, re.I))

    is_vroid = hit(r"\bvroid\b", {"vroid", "vroidstudio"})
    if is_vroid:
        styles.append("vroid_made")
    if hit(
        r"ちび|チビ|\bchibi\b|デフォルメ|sdキャラ|ミニキャラ|ぷち|2頭身|3頭身|二頭身|三頭身|頭身低|mini\s*avatar|\bsmol\b",
        {"chibi", "ちびキャラ", "デフォルメ", "sd"},
    ):
        styles.append("chibi_deformed")
    if hit(
        r"ローポリ|low[\s-]?poly|\bps1\b|\bps2\b|レトロ|\bretro\b|ドット|\bvoxel\b|ボクセル|ローポリゴン|超軽量|軽量アバター|#?256fes|256ポリ",
        {"lowpoly", "low-poly", "ローポリ", "ps1", "retro", "voxel", "256fes"},
    ) or (polycount is not None and polycount <= 10000):
        styles.append("low_poly_retro")
    if hit(
        r"ケモノ|けもの|\bkemono\b|\bfurry\b|獣人|獣耳|ケモミミ|\banthro\b|サメ|オオカミ|狼|キツネ|狐|ねこ|猫耳|うさぎ|ウサギ|ドラゴン|竜|犬|\bdog\b|cat\s*girl|\bfox\b|\bwolf\b|\bshark\b|\bdragon\b|\bbunny\b|kemonomimi",
        {"furry", "kemono", "ケモノ", "獣人", "ケモミミ", "cat", "fox", "wolf", "dragon", "サメ"},
    ):
        styles.append("kemono_furry")
    if hit(
        r"マスコット|\bmascot\b|クリーチャー|\bcreature\b|モンスター|\bmonster\b|スライム|幽霊|おばけ|\bghost\b|人外|ゆるキャラ|ぬいぐるみ|\bplush\b|動物|\banimal\b|ペンギン|カエル|\bfrog\b|\bpenguin\b|\bbear\b|くま|クマ|パンダ|\bpanda\b",
        {"マスコット", "mascot", "creature", "monster", "人外", "animal", "animals"},
    ):
        styles.append("mascot_creature")
    # Exclude "Quest/Android" OS mentions when matching mecha/android characters
    mecha_text = re.sub(r"(?:quest\s*/\s*android|android\s*(?:対応|版|vr|quest|向け))", "", blob, flags=re.I)
    if hit(
        r"メカ|\bmecha\b|ロボット|\brobot\b|サイバー|\bcyber(?:punk)?\b|アンドロイド|サイボーグ|\bcyborg\b|\bsci-?fi\b|装甲|\bgundam\b|ロボットアバター|メカ娘",
        {"mecha", "robot", "sci-fi", "cyberpunk", "メカ", "ロボット", "サイバー", "sf"},
        text=mecha_text,
    ):
        styles.append("mecha_scifi")
    # Require strong base-body intent (title/tags or explicit base-body phrases)
    if hit(
        r"素体|base\s*body|body\s*base|素体モデル|テンプレートアバター|template\s*avatar|マネキン|\bmannequin\b",
        {"素体", "base", "template", "素体モデル"},
        text=header_blob,
    ) or hit(r"素体モデル|人型素体|base\s*body|body\s*base|アバター素体|素体アバター"):
        styles.append("base_body")
    if hit(
        r"ゴシック|\bgothic\b|魔女|\bwitch\b|悪魔|\bdemon\b|\bdevil\b|天使|\bangel\b|エルフ|\belf\b|吸血鬼|\bvampire\b|メイド|\bmaid\b|魔法|\bmagic\b|騎士|\bknight\b|ファンタジー|\bfantasy\b|和風|着物|巫女|\bsamurai\b|\bninja\b|\bkimono\b|サキュバス|\bsuccubus\b",
        {"fantasy", "gothic", "maid", "elf", "demon", "angel", "和風", "ファンタジー"},
    ):
        styles.append("fantasy_gothic")
    if hit(
        r"男性|男子|少年|お兄さん|イケメン|ショタ|男の子|\bboy\b|\bmale\b|\bikemen\b|\bshota\b|男性アバター",
        {"male", "boy", "男性", "男子", "少年", "イケメン", "男性アバター"},
        text=header_blob + " " + blob[:500],
    ):
        styles.append("male")
    if hit(
        r"女性|女子|少女|お姉さん|女の子|美少女|\bgirl\b|\bfemale\b|\bbishoujo\b|メイド|魔法少女|女性アバター",
        {"female", "girl", "女性", "女子", "少女", "美少女", "女性アバター"},
        text=header_blob + " " + blob[:500],
    ):
        styles.append("female")
    if hit(
        r"アニメ|\banime\b|美少女|トゥーン|\btoon\b|セルルック|\bvroid\b|\bvtuber\b|二次元|kawaii",
        {"anime", "アニメ", "美少女", "vroid", "vtuber", "kawaii"},
    ) or is_vroid:
        styles.append("anime")

    if not styles:
        styles.append("general_stylized")

    # Determine primary bucket in priority order for curated showcase tables
    if "base_body" in styles:
        primary = "base_body"
    elif "low_poly_retro" in styles:
        primary = "low_poly_retro"
    elif "chibi_deformed" in styles:
        primary = "chibi_deformed"
    elif "mecha_scifi" in styles:
        primary = "mecha_scifi"
    elif "mascot_creature" in styles:
        primary = "mascot_creature"
    elif "kemono_furry" in styles:
        primary = "kemono_furry"
    elif "male" in styles and "female" not in styles:
        primary = "male_anime"
    elif "fantasy_gothic" in styles:
        primary = "fantasy_gothic"
    elif "vroid_made" in styles:
        primary = "vroid_anime"
    elif "anime" in styles or "female" in styles:
        primary = "anime_character"
    else:
        primary = "general_stylized"

    return sorted(set(styles)), primary


def detect_license_flags(blob: str, filenames: list[str]) -> list[str]:
    fblob = " ".join(filenames)
    combined = blob + "\n" + fblob
    flags: list[str] = []
    checks = [
        ("VN3", r"\bvn3\b|vn3ライセンス|vn3\s*license"),
        ("CC0", r"\bcc0\b|public\s*domain|パブリックドメイン|著作権放棄"),
        ("CC-BY", r"\bcc[\s-]?by\b|クリエイティブ・?コモンズ|creative\s*commons"),
        ("MIT", r"\bmit\s*license\b|mitライセンス"),
        ("commercial_ok", r"商用利用\s*(?:可|ok|○|可能|許可)|commercial\s*(?:use\s*)?(?:ok|allowed|permitted|yes)"),
        ("commercial_no", r"商用利用\s*(?:不可|ng|×|禁止)|non-?commercial|no\s*commercial"),
        ("modify_ok", r"改変\s*(?:可|ok|○|自由|可能)|modification\s*(?:ok|allowed)|自由(?:に)?改変"),
        ("redistribute_no", r"再配布\s*(?:不可|ng|×|禁止)|二次配布\s*(?:不可|禁止)|no\s*redistribution|do\s*not\s*redistribute"),
        ("vtuber_stream_ok", r"配信\s*(?:ok|可|○|可能)|vtuber(?:活動)?\s*(?:ok|可)|streaming\s*(?:ok|allowed)|収益化\s*(?:ok|可)"),
        ("credit_required", r"クレジット表記\s*(?:必須|必要)|credit\s*required|表記必須"),
        ("credit_optional", r"クレジット表記\s*(?:不要|任意)|no\s*credit\s*required|表記不要"),
    ]
    for name, pat in checks:
        if re.search(pat, combined, re.I):
            flags.append(name)
    return flags


def parse_booth_item(raw: dict[str, Any], sources: list[str]) -> dict[str, Any] | None:
    """Convert raw Booth item JSON into a normalized 3D character reference record."""
    if not raw or raw.get("is_adult") or raw.get("is_end_of_sale") or raw.get("is_sold_out"):
        return None

    variations = raw.get("variations") or []
    free_variations: list[dict[str, Any]] = []
    paid_variations: list[dict[str, Any]] = []
    all_free_filenames: list[str] = []

    for v in variations:
        price = v.get("price")
        if price is None:
            continue
        vname = v.get("name") or ""
        if price == 0:
            dl = v.get("downloadable") or {}
            files = []
            for f in dl.get("no_musics") or []:
                fname = f.get("name") or f.get("file_name") or ""
                if fname:
                    all_free_filenames.append(fname)
                files.append(
                    {
                        "name": fname,
                        "extension": f.get("file_extension") or "",
                        "size": f.get("file_size") or "",
                        "url": f.get("url") or "",
                    }
                )
            if files:
                free_variations.append(
                    {
                        "name": vname or "Free Download",
                        "price": 0,
                        "files": files,
                    }
                )
        else:
            paid_variations.append({"name": vname, "price": price})

    if not free_variations:
        return None

    # Determine free tier classification
    if not paid_variations:
        free_tier_type = "fully_free"
        is_fully_free = True
    else:
        all_paid_are_tips = all(
            bool(TIP_VARIATION_RE.search(pv["name"] or "")) for pv in paid_variations
        )
        free_looks_trial = any(
            bool(TRIAL_VARIATION_RE.search(fv["name"] or "")) for fv in free_variations
        )
        if all_paid_are_tips and not free_looks_trial:
            free_tier_type = "free_with_optional_tip"
            is_fully_free = True
        else:
            free_tier_type = "free_variation_or_demo"
            is_fully_free = False

    name = (raw.get("name") or "").strip()
    description = (raw.get("description") or "").strip()
    tags = [t.get("name", "").strip() for t in (raw.get("tags") or []) if t.get("name")]
    tags_lower = {t.lower() for t in tags}

    blob = "\n".join([name, " ".join(tags), description, " ".join(all_free_filenames)])

    # Confirm VRM relevance
    if not re.search(r"vrm", blob, re.I):
        return None

    polycount = parse_polycount(description + "\n" + name)
    material_count = parse_small_count(
        description,
        [
            r"(?:マテリアル数?|materials?)\s*[:：=＝約]?\s*(\d{1,3})",
            r"(\d{1,3})\s*(?:マテリアル|materials?\b)",
        ],
        1,
        100,
    )
    bone_count = parse_small_count(
        description,
        [
            r"(?:ボーン数?|bones?)\s*[:：=＝約]?\s*(\d{1,4})",
            r"(\d{1,4})\s*(?:ボーン|bones?\b)",
        ],
        10,
        1500,
    )

    vrm_versions = detect_vrm_versions(blob, tags_lower)
    formats = detect_formats(blob, tags_lower, all_free_filenames)
    shaders = detect_shaders(blob, tags_lower)
    rig_features = detect_rig_features(blob, tags_lower)
    tools = detect_tools(blob, tags_lower)
    styles, primary_style = detect_styles(name, blob, tags_lower, polycount)
    license_flags = detect_license_flags(
        name + "\n" + " ".join(tags) + "\n" + description, all_free_filenames
    )

    images = [
        img.get("original")
        for img in (raw.get("images") or [])
        if img and img.get("original")
    ]
    shop = raw.get("shop") or {}
    category = (raw.get("category") or {}).get("name") or "3D Characters"

    # Clean excerpt for quick browsing
    clean_desc = re.sub(r"\s+", " ", description).strip()
    excerpt = clean_desc[:360] + ("..." if len(clean_desc) > 360 else "")

    return {
        "id": int(raw["id"]),
        "name": name,
        "url": raw.get("url") or f"https://booth.pm/en/items/{raw['id']}",
        "category": category,
        "shop_name": (shop.get("name") or "").strip(),
        "shop_url": shop.get("url") or "",
        "published_at": raw.get("published_at") or "",
        "wish_lists_count": int(raw.get("wish_lists_count") or 0),
        "price_label": raw.get("price") or "0 JPY",
        "is_fully_free": is_fully_free,
        "free_tier_type": free_tier_type,
        "primary_style": primary_style,
        "styles": styles,
        "vrm_versions": vrm_versions,
        "formats": formats,
        "polycount_triangles": polycount,
        "material_count": material_count,
        "bone_count": bone_count,
        "shaders": shaders,
        "rig_features": rig_features,
        "creation_tools": tools,
        "license_flags": license_flags,
        "tags": tags,
        "thumbnail_url": images[0] if images else "",
        "image_urls": images,
        "free_variations": free_variations,
        "paid_variations": paid_variations,
        "description_excerpt": excerpt,
        "description": description,
        "sources": sorted(sources),
    }


def fetch_all_items(
    id_sources: dict[int, list[str]],
    cache_path: Path,
    workers: int = 8,
    limit: int | None = None,
) -> list[dict[str, Any]]:
    """Fetch item JSONs concurrently with disk cache/resume support."""
    cached: dict[int, dict[str, Any]] = {}
    if cache_path.exists():
        with cache_path.open("r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    rec = json.loads(line)
                    cached[int(rec["id"])] = rec
                except Exception:
                    pass
        print(f"[fetch] loaded {len(cached)} cached raw items", flush=True)

    target_ids = sorted(id_sources.keys())
    if limit is not None:
        target_ids = target_ids[:limit]

    missing_ids = [iid for iid in target_ids if iid not in cached]
    print(
        f"[fetch] total targets={len(target_ids)}, need to fetch={len(missing_ids)}",
        flush=True,
    )

    def fetch_one(iid: int) -> tuple[int, dict[str, Any] | None]:
        body = http_get(f"https://booth.pm/en/items/{iid}.json")
        if not body:
            return iid, None
        try:
            return iid, json.loads(body)
        except json.JSONDecodeError:
            return iid, None

    if missing_ids:
        cache_path.parent.mkdir(parents=True, exist_ok=True)
        done = 0
        t0 = time.time()
        with cache_path.open("a", encoding="utf-8") as cf:
            with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as ex:
                for iid, data in ex.map(fetch_one, missing_ids):
                    done += 1
                    if data is not None:
                        cached[iid] = data
                        cf.write(json.dumps(data, ensure_ascii=False) + "\n")
                    if done % 100 == 0 or done == len(missing_ids):
                        elapsed = time.time() - t0
                        rate = done / max(elapsed, 0.1)
                        print(
                            f"[fetch] {done}/{len(missing_ids)} ({rate:.1f} items/s)",
                            flush=True,
                        )

    parsed: list[dict[str, Any]] = []
    for iid in target_ids:
        raw = cached.get(iid)
        if not raw:
            continue
        item = parse_booth_item(raw, id_sources.get(iid, []))
        if item is not None:
            parsed.append(item)

    parsed.sort(key=lambda x: (-x["wish_lists_count"], -x["id"]))
    print(f"[parse] kept {len(parsed)} verified free VRM 3D character models", flush=True)
    return parsed


def build_sqlite(items: list[dict[str, Any]], db_path: Path) -> None:
    """Build normalized SQLite database with FTS5 search index."""
    if db_path.exists():
        db_path.unlink()
    db_path.parent.mkdir(parents=True, exist_ok=True)

    conn = sqlite3.connect(str(db_path))
    cur = conn.cursor()

    cur.executescript(
        """
        PRAGMA journal_mode=OFF;
        PRAGMA synchronous=OFF;

        CREATE TABLE items (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            url TEXT NOT NULL,
            category TEXT NOT NULL,
            shop_name TEXT NOT NULL,
            shop_url TEXT NOT NULL,
            published_at TEXT NOT NULL,
            wish_lists_count INTEGER NOT NULL,
            price_label TEXT NOT NULL,
            is_fully_free INTEGER NOT NULL,
            free_tier_type TEXT NOT NULL,
            primary_style TEXT NOT NULL,
            styles_json TEXT NOT NULL,
            vrm_versions_json TEXT NOT NULL,
            formats_json TEXT NOT NULL,
            polycount_triangles INTEGER,
            material_count INTEGER,
            bone_count INTEGER,
            shaders_json TEXT NOT NULL,
            rig_features_json TEXT NOT NULL,
            creation_tools_json TEXT NOT NULL,
            license_flags_json TEXT NOT NULL,
            tags_json TEXT NOT NULL,
            thumbnail_url TEXT NOT NULL,
            image_urls_json TEXT NOT NULL,
            free_variations_json TEXT NOT NULL,
            paid_variations_json TEXT NOT NULL,
            description_excerpt TEXT NOT NULL,
            description TEXT NOT NULL,
            has_blend INTEGER NOT NULL,
            has_fbx INTEGER NOT NULL,
            has_unitypackage INTEGER NOT NULL,
            has_vrm_direct INTEGER NOT NULL,
            is_vrm1 INTEGER NOT NULL,
            is_quest_ready INTEGER NOT NULL,
            is_arkit_ready INTEGER NOT NULL,
            is_vroid INTEGER NOT NULL,
            is_commercial_ok INTEGER NOT NULL,
            is_cc0 INTEGER NOT NULL
        );

        CREATE TABLE item_tags (
            item_id INTEGER NOT NULL,
            tag TEXT NOT NULL,
            tag_lower TEXT NOT NULL,
            FOREIGN KEY(item_id) REFERENCES items(id)
        );

        CREATE TABLE item_styles (
            item_id INTEGER NOT NULL,
            style TEXT NOT NULL,
            FOREIGN KEY(item_id) REFERENCES items(id)
        );

        CREATE TABLE item_files (
            item_id INTEGER NOT NULL,
            variation_name TEXT NOT NULL,
            file_name TEXT NOT NULL,
            file_extension TEXT NOT NULL,
            file_size TEXT NOT NULL,
            download_url TEXT NOT NULL,
            FOREIGN KEY(item_id) REFERENCES items(id)
        );

        CREATE INDEX idx_items_wishes ON items(wish_lists_count DESC);
        CREATE INDEX idx_items_primary_style ON items(primary_style);
        CREATE INDEX idx_items_polycount ON items(polycount_triangles);
        CREATE INDEX idx_items_flags ON items(is_fully_free, has_blend, is_vrm1, is_quest_ready, is_vroid);
        CREATE INDEX idx_item_tags_lower ON item_tags(tag_lower);
        CREATE INDEX idx_item_styles_style ON item_styles(style);

        CREATE VIRTUAL TABLE items_fts USING fts5(
            name,
            shop_name,
            tags_text,
            styles_text,
            formats_text,
            shaders_text,
            rig_text,
            description,
            content='items',
            content_rowid='id',
            tokenize='unicode61'
        );
        """
    )

    for it in items:
        formats = set(it["formats"])
        vrm_vs = set(it["vrm_versions"])
        rigs = set(it["rig_features"])
        styles = set(it["styles"])
        lics = set(it["license_flags"])

        cur.execute(
            """
            INSERT INTO items VALUES (
                ?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,
                ?,?,?,?,?,?,?,?,?,?
            )
            """,
            (
                it["id"],
                it["name"],
                it["url"],
                it["category"],
                it["shop_name"],
                it["shop_url"],
                it["published_at"],
                it["wish_lists_count"],
                it["price_label"],
                1 if it["is_fully_free"] else 0,
                it["free_tier_type"],
                it["primary_style"],
                json.dumps(it["styles"], ensure_ascii=False),
                json.dumps(it["vrm_versions"], ensure_ascii=False),
                json.dumps(it["formats"], ensure_ascii=False),
                it["polycount_triangles"],
                it["material_count"],
                it["bone_count"],
                json.dumps(it["shaders"], ensure_ascii=False),
                json.dumps(it["rig_features"], ensure_ascii=False),
                json.dumps(it["creation_tools"], ensure_ascii=False),
                json.dumps(it["license_flags"], ensure_ascii=False),
                json.dumps(it["tags"], ensure_ascii=False),
                it["thumbnail_url"],
                json.dumps(it["image_urls"], ensure_ascii=False),
                json.dumps(it["free_variations"], ensure_ascii=False),
                json.dumps(it["paid_variations"], ensure_ascii=False),
                it["description_excerpt"],
                it["description"],
                1 if "blend" in formats else 0,
                1 if "fbx" in formats else 0,
                1 if "unitypackage" in formats else 0,
                1 if "vrm_direct" in formats else 0,
                1 if "1.0" in vrm_vs else 0,
                1 if "Quest_Android" in rigs else 0,
                1 if "ARKit_PerfectSync" in rigs else 0,
                1 if "vroid_made" in styles else 0,
                1 if ("commercial_ok" in lics or "CC0" in lics or "MIT" in lics) else 0,
                1 if "CC0" in lics else 0,
            ),
        )

        cur.execute(
            """
            INSERT INTO items_fts(
                rowid, name, shop_name, tags_text, styles_text,
                formats_text, shaders_text, rig_text, description
            ) VALUES (?,?,?,?,?,?,?,?,?)
            """,
            (
                it["id"],
                it["name"],
                it["shop_name"],
                " ".join(it["tags"]),
                " ".join(it["styles"]),
                " ".join(it["formats"]),
                " ".join(it["shaders"]),
                " ".join(it["rig_features"]),
                it["description"],
            ),
        )

        for tag in it["tags"]:
            cur.execute(
                "INSERT INTO item_tags VALUES (?,?,?)",
                (it["id"], tag, tag.lower()),
            )
        for st in it["styles"]:
            cur.execute("INSERT INTO item_styles VALUES (?,?)", (it["id"], st))
        for fv in it["free_variations"]:
            for f in fv.get("files") or []:
                cur.execute(
                    "INSERT INTO item_files VALUES (?,?,?,?,?,?)",
                    (
                        it["id"],
                        fv.get("name") or "",
                        f.get("name") or "",
                        f.get("extension") or "",
                        f.get("size") or "",
                        f.get("url") or "",
                    ),
                )

    conn.commit()
    cur.execute("VACUUM")
    conn.close()
    print(f"[sqlite] wrote {db_path} ({db_path.stat().st_size / 1024:.1f} KB)", flush=True)


def percentile(sorted_vals: list[int], pct: float) -> int:
    if not sorted_vals:
        return 0
    k = (len(sorted_vals) - 1) * (pct / 100.0)
    f = math.floor(k)
    c = math.ceil(k)
    if f == c:
        return sorted_vals[int(k)]
    return int(round(sorted_vals[f] * (c - k) + sorted_vals[c] * (k - f)))


def compute_stats(items: list[dict[str, Any]]) -> dict[str, Any]:
    style_counts = Counter()
    primary_style_counts = Counter()
    format_counts = Counter()
    vrm_version_counts = Counter()
    shader_counts = Counter()
    rig_counts = Counter()
    tool_counts = Counter()
    license_counts = Counter()
    tag_counts = Counter()
    tier_counts = Counter()

    polys_all: list[int] = []
    polys_by_style: dict[str, list[int]] = defaultdict(list)

    for it in items:
        primary_style_counts[it["primary_style"]] += 1
        tier_counts[it["free_tier_type"]] += 1
        for s in it["styles"]:
            style_counts[s] += 1
        for f in it["formats"]:
            format_counts[f] += 1
        for v in it["vrm_versions"]:
            vrm_version_counts[v] += 1
        for sh in it["shaders"]:
            shader_counts[sh] += 1
        for r in it["rig_features"]:
            rig_counts[r] += 1
        for tl in it["creation_tools"]:
            tool_counts[tl] += 1
        for lc in it["license_flags"]:
            license_counts[lc] += 1
        for tg in it["tags"]:
            tag_counts[tg] += 1
        p = it["polycount_triangles"]
        if p is not None:
            polys_all.append(p)
            for s in it["styles"]:
                polys_by_style[s].append(p)

    def summarize_polys(vals: list[int]) -> dict[str, Any]:
        sv = sorted(vals)
        if not sv:
            return {"count": 0}
        return {
            "count": len(sv),
            "min": sv[0],
            "p25": percentile(sv, 25),
            "median": int(round(statistics.median(sv))),
            "p75": percentile(sv, 75),
            "p90": percentile(sv, 90),
            "max": sv[-1],
        }

    poly_by_style_summary = {
        k: summarize_polys(v)
        for k, v in sorted(polys_by_style.items())
        if len(v) >= 3
    }

    return {
        "scraped_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "source": "https://booth.pm/en/browse/3D%20Characters (max_price=0, adult=omit, VRM union)",
        "total_items": len(items),
        "fully_free_count": sum(1 for x in items if x["is_fully_free"]),
        "free_tier_breakdown": dict(tier_counts.most_common()),
        "primary_style_counts": dict(primary_style_counts.most_common()),
        "style_tag_counts": dict(style_counts.most_common()),
        "format_counts": dict(format_counts.most_common()),
        "vrm_version_counts": dict(vrm_version_counts.most_common()),
        "shader_counts": dict(shader_counts.most_common()),
        "rig_feature_counts": dict(rig_counts.most_common()),
        "creation_tool_counts": dict(tool_counts.most_common()),
        "license_flag_counts": dict(license_counts.most_common()),
        "top_tags": dict(tag_counts.most_common(40)),
        "polycount_overall": summarize_polys(polys_all),
        "polycount_by_style": poly_by_style_summary,
    }


def md_escape(s: str) -> str:
    return s.replace("|", "\\|").replace("\n", " ").replace("\r", " ").strip()


def write_generated_references(
    items: list[dict[str, Any]], stats: dict[str, Any], refs_dir: Path
) -> None:
    refs_dir.mkdir(parents=True, exist_ok=True)

    # 1. catalog-summary.md
    lines = [
        "# Booth.pm Free VRM 3D Character Catalog Summary",
        "",
        f"- **Last scraped (UTC):** `{stats['scraped_at_utc']}`",
        f"- **Source:** `{stats['source']}`",
        f"- **Total verified free VRM character models:** **{stats['total_items']:,}**",
        f"- **Fully free (incl. optional tip jar):** **{stats['fully_free_count']:,}**",
        f"- **Free demo / lite variation alongside paid full tier:** **{stats['total_items'] - stats['fully_free_count']:,}**",
        "",
        "## Style & Archetype Distribution",
        "",
        "| Style Label | Models |",
        "| --- | ---: |",
    ]
    for k, v in stats["style_tag_counts"].items():
        lines.append(f"| `{k}` | {v:,} |")

    lines += [
        "",
        "## Included Formats & Source Files",
        "",
        "| Format | Models |",
        "| --- | ---: |",
    ]
    for k, v in stats["format_counts"].items():
        lines.append(f"| `{k}` | {v:,} |")

    lines += [
        "",
        "## VRM Version, Shaders & Rig Capabilities",
        "",
        "| Metric | Models |",
        "| --- | ---: |",
    ]
    for k, v in stats["vrm_version_counts"].items():
        lines.append(f"| VRM `{k}` | {v:,} |")
    for k, v in stats["shader_counts"].items():
        lines.append(f"| Shader: `{k}` | {v:,} |")
    for k, v in stats["rig_feature_counts"].items():
        lines.append(f"| Rig / Platform: `{k}` | {v:,} |")

    lines += [
        "",
        "## Empirical Triangle / Polycount Budgets (Parsed from Creator Specs)",
        "",
        "| Group | Samples | Min | P25 | Median | P75 | P90 |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    ov = stats["polycount_overall"]
    if ov.get("count"):
        lines.append(
            f"| **All parsed VRM models** | {ov['count']} | {ov['min']:,} | {ov['p25']:,} | **{ov['median']:,}** | {ov['p75']:,} | {ov['p90']:,} |"
        )
    for st, pv in stats["polycount_by_style"].items():
        lines.append(
            f"| `{st}` | {pv['count']} | {pv['min']:,} | {pv['p25']:,} | **{pv['median']:,}** | {pv['p75']:,} | {pv['p90']:,} |"
        )

    lines += [
        "",
        "## License & Terms Signals",
        "",
        "| Signal | Models |",
        "| --- | ---: |",
    ]
    for k, v in stats["license_flag_counts"].items():
        lines.append(f"| `{k}` | {v:,} |")

    lines += [
        "",
        "## Top 30 Booth Tags",
        "",
        ", ".join(f"`{k}` ({v})" for k, v in list(stats["top_tags"].items())[:30]),
        "",
    ]

    (refs_dir / "catalog-summary.md").write_text("\n".join(lines), encoding="utf-8")

    # 2. top-picks-by-style.md
    def make_table(subset: list[dict[str, Any]], max_rows: int = 12) -> list[str]:
        tbl = [
            "| ID | Model | Creator | Wishes | Polys | Formats | Key Specs |",
            "| --- | --- | --- | ---: | ---: | --- | --- |",
        ]
        for it in subset[:max_rows]:
            polys = f"{it['polycount_triangles']:,}" if it["polycount_triangles"] else "-"
            fmts = ", ".join(it["formats"][:4])
            specs = []
            if "1.0" in it["vrm_versions"]:
                specs.append("VRM1.0")
            if "Quest_Android" in it["rig_features"]:
                specs.append("Quest")
            if "ARKit_PerfectSync" in it["rig_features"]:
                specs.append("ARKit52")
            if "PhysBones" in it["rig_features"]:
                specs.append("PhysBones")
            if "CC0" in it["license_flags"]:
                specs.append("CC0")
            elif "VN3" in it["license_flags"]:
                specs.append("VN3")
            elif "commercial_ok" in it["license_flags"]:
                specs.append("Commercial OK")
            if not it["is_fully_free"]:
                specs.append("Free tier/demo")
            name_disp = md_escape(it["name"])[:54]
            shop_disp = md_escape(it["shop_name"])[:22]
            tbl.append(
                f"| `{it['id']}` | [{name_disp}]({it['url']}) | {shop_disp} | {it['wish_lists_count']:,} | {polys} | `{fmts}` | {', '.join(specs) or '-'} |"
            )
        return tbl

    sections = [
        (
            "Top Overall Free VRM 3D Characters (Non-VRoid Scratch / Full Custom First)",
            "Highest-wishlisted custom 3D VRM models for studying topology, silhouette, shading, and rigging.",
            [x for x in items if x["is_fully_free"] and "vroid_made" not in x["styles"]],
            15,
        ),
        (
            "Blender Source (`.blend` / Blender Tagged) Included",
            "Best references when modeling or rigging directly in Blender / Blender MCP.",
            [x for x in items if "blend" in x["formats"]],
            15,
        ),
        (
            "Chibi, Deformed & Low-Poly / Retro Models",
            "Compact head-to-body ratios (2–4 heads tall), clean low-poly silhouettes, and PS1/PS2/mobile budgets.",
            [
                x
                for x in items
                if ("chibi_deformed" in x["styles"] or "low_poly_retro" in x["styles"])
            ],
            15,
        ),
        (
            "Base Bodies & Avatar Templates (素体 / Base)",
            "Clean anatomical proportion and edge-flow study models.",
            [x for x in items if "base_body" in x["styles"]],
            12,
        ),
        (
            "Kemono, Furry & Non-Human Characters",
            "Reference rigs for snouts, animal ears, digitigrade legs, and SpringBone/PhysBone tails.",
            [x for x in items if "kemono_furry" in x["styles"]],
            12,
        ),
        (
            "Mecha, Sci-Fi & Hard-Surface Characters",
            "Segmented armor, mechanical joints, visor/emissive materials, and rigid-bone setups.",
            [x for x in items if "mecha_scifi" in x["styles"]],
            12,
        ),
        (
            "Male Anime & Stylized Characters",
            "Broader shoulder ratios, sharp jaw/brow topology, and short-hair clump construction.",
            [x for x in items if "male" in x["styles"] and "female" not in x["styles"]],
            12,
        ),
        (
            "VRM 1.0 Native & ARKit 52 PerfectSync Ready",
            "Modern VRM 1.0 spring/expression standard and 52-blendshape facial tracking setups.",
            [
                x
                for x in items
                if ("1.0" in x["vrm_versions"] or "ARKit_PerfectSync" in x["rig_features"])
            ],
            12,
        ),
        (
            "Quest / Mobile Lightweight Optimized",
            "Strict polygon, bone, and material budgets proven on Quest/Android.",
            [x for x in items if "Quest_Android" in x["rig_features"]],
            12,
        ),
        (
            "CC0 / Permissive / Commercial-Friendly Models",
            "Models explicitly signaling CC0, MIT, or commercial-use-OK terms (always verify exact Booth page ToS before commercial shipping).",
            [
                x
                for x in items
                if (
                    "CC0" in x["license_flags"]
                    or "MIT" in x["license_flags"]
                    or "commercial_ok" in x["license_flags"]
                )
            ],
            12,
        ),
    ]

    tp_lines = [
        "# Top Free Booth VRM 3D Character References by Style & Capability",
        "",
        "Curated from the live Booth.pm free VRM catalog. Use `python scripts/query_vrm.py --inspect <ID>` to view full parsed specs, preview image URLs, free downloadable filenames, and licensing notes for any model.",
        "",
    ]
    for title, desc, subset, max_r in sections:
        if not subset:
            continue
        tp_lines += [f"## {title}", "", desc, ""]
        tp_lines += make_table(subset, max_rows=max_r)
        tp_lines.append("")

    (refs_dir / "top-picks-by-style.md").write_text("\n".join(tp_lines), encoding="utf-8")
    print(f"[refs] updated catalog-summary.md and top-picks-by-style.md", flush=True)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Scrape free VRM 3D Character models from Booth.pm and build skill database."
    )
    parser.add_argument(
        "--root",
        type=Path,
        default=Path(__file__).resolve().parent.parent,
        help="Skill repo root directory",
    )
    parser.add_argument(
        "--workers", type=int, default=8, help="Concurrent JSON fetch workers"
    )
    parser.add_argument(
        "--max-pages",
        type=int,
        default=25,
        help="Max browse pages per query source",
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=None,
        help="Optional cap on total items fetched (for testing)",
    )
    parser.add_argument(
        "--rebuild-only",
        action="store_true",
        help="Skip network crawl and rebuild DB/references from cached raw JSONL",
    )
    args = parser.parse_args()

    root: Path = args.root
    db_dir = root / "database"
    refs_dir = root / "references"
    cache_path = db_dir / ".raw_booth_cache.jsonl"
    ids_path = db_dir / ".raw_item_ids.json"

    if args.rebuild_only and ids_path.exists():
        id_sources = {int(k): v for k, v in json.loads(ids_path.read_text(encoding="utf-8")).items()}
    else:
        id_sources = collect_item_ids(max_pages_per_source=args.max_pages)
        db_dir.mkdir(parents=True, exist_ok=True)
        ids_path.write_text(
            json.dumps({str(k): v for k, v in id_sources.items()}, ensure_ascii=False),
            encoding="utf-8",
        )

    items = fetch_all_items(
        id_sources=id_sources,
        cache_path=cache_path,
        workers=args.workers,
        limit=args.limit,
    )

    # Write portable JSONL
    jsonl_path = db_dir / "vrm_models.jsonl"
    with jsonl_path.open("w", encoding="utf-8") as f:
        for it in items:
            f.write(json.dumps(it, ensure_ascii=False) + "\n")
    print(f"[jsonl] wrote {jsonl_path} ({len(items)} items)", flush=True)

    # Write SQLite + FTS5
    build_sqlite(items, db_dir / "vrm_models.sqlite")

    # Write stats.json & auto-generated references
    stats = compute_stats(items)
    stats_path = db_dir / "stats.json"
    stats_path.write_text(
        json.dumps(stats, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(f"[stats] wrote {stats_path}", flush=True)

    write_generated_references(items, stats, refs_dir)

    # Re-index local/bundled .vrm/.fbx/.blend assets so local_assets table stays populated
    try:
        import vrm_assets

        vrm_assets.cmd_index_local(db_dir / "vrm_models.sqlite", [], False, False)
    except Exception as e:
        print(f"[warn] skipped local asset re-index: {e}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
