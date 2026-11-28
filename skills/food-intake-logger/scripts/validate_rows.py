#!/usr/bin/env python3
"""Deterministic macro scaler, schema validator, and daily-total calculator for food-intake-logger."""

from __future__ import annotations

import argparse
import datetime as dt
import json
import math
import re
import sys
from pathlib import Path
from typing import Any

ALLOWED_UNITS = {"g", "ml", "unit", "tbsp", "tsp", "scoop", "slice"}
ALLOWED_MEALS = {"Breakfast", "Lunch", "Dinner", "Snack"}
ALLOWED_CONFIDENCE = {"exact", "staple", "estimated"}
DATE_RE = re.compile(r"^(\d{4})/(\d{2})/(\d{2})$")
ABV_RE = re.compile(r"(\d+(?:\.\d+)?)\s*%\s*abv", re.IGNORECASE)
ALCOHOL_KEYWORDS = re.compile(
    r"\b(abv|whisky|whiskey|bourbon|scotch|vodka|gin|rum|tequila|mezcal|brandy|cognac|wine|prosecco|champagne|beer|lager|ipa|stout|cider|sake|liqueur)\b",
    re.IGNORECASE,
)


def _is_plain_number(val: Any) -> bool:
    if isinstance(val, bool) or val is None:
        return False
    if isinstance(val, (int, float)):
        return math.isfinite(val)
    return False


def _parse_date(date_str: Any) -> str | None:
    if not isinstance(date_str, str):
        return None
    match = DATE_RE.match(date_str.strip())
    if not match:
        return None
    year, month, day = (int(match.group(1)), int(match.group(2)), int(match.group(3)))
    try:
        dt.date(year, month, day)
    except ValueError:
        return None
    return f"{year:04d}/{month:02d}/{day:02d}"


def _fmt_num(val: float) -> str:
    rounded = round(val, 2)
    if rounded.is_integer():
        return str(int(rounded))
    text = f"{rounded:.2f}".rstrip("0").rstrip(".")
    return text


def scale_macros(
    base_amount: float,
    amount: float,
    calories: float,
    protein: float,
    carbs: float,
    fat: float,
) -> dict[str, int | float]:
    if base_amount <= 0:
        raise ValueError("base_amount must be > 0.")
    if amount <= 0:
        raise ValueError("amount must be > 0.")
    factor = amount / base_amount
    return {
        "amount": round(amount, 2),
        "calories": int(round(calories * factor)),
        "protein": round(protein * factor, 1),
        "carbs": round(carbs * factor, 1),
        "fat": round(fat * factor, 1),
    }


def validate_food_row(row: dict[str, Any], index: int) -> tuple[dict[str, Any] | None, list[str]]:
    errors: list[str] = []
    prefix = f"Row {index}"

    if not isinstance(row, dict):
        return None, [f"{prefix}: row must be a JSON object."]

    norm_date = _parse_date(row.get("date"))
    if not norm_date:
        errors.append(f"{prefix}: 'date' ({row.get('date')!r}) must be valid YYYY/MM/DD.")

    ingredient = row.get("ingredient")
    if not isinstance(ingredient, str) or not ingredient.strip():
        errors.append(f"{prefix}: 'ingredient' must be a non-empty string.")
        ingredient_clean = ""
    else:
        ingredient_clean = ingredient.strip()

    amount = row.get("amount")
    if not _is_plain_number(amount) or float(amount) <= 0:
        errors.append(
            f"{prefix}: 'amount' ({amount!r}) must be a plain positive number without units or symbols."
        )

    unit = row.get("unit")
    if not isinstance(unit, str) or unit not in ALLOWED_UNITS:
        errors.append(
            f"{prefix}: 'unit' ({unit!r}) must be one of {sorted(ALLOWED_UNITS)}."
        )

    calories = row.get("calories")
    if not _is_plain_number(calories) or float(calories) < 0 or not float(calories).is_integer():
        errors.append(
            f"{prefix}: 'calories' ({calories!r}) must be a plain non-negative integer."
        )

    macros: dict[str, float] = {}
    for field in ("protein", "carbs", "fat"):
        val = row.get(field)
        if not _is_plain_number(val) or float(val) < 0:
            errors.append(
                f"{prefix}: '{field}' ({val!r}) must be a plain non-negative number."
            )
        else:
            fval = float(val)
            if abs(round(fval, 1) - fval) > 1e-6:
                errors.append(
                    f"{prefix}: '{field}' ({val!r}) must be rounded to at most 1 decimal place."
                )
            macros[field] = round(fval, 1)

    meal = row.get("meal")
    if not isinstance(meal, str) or meal not in ALLOWED_MEALS:
        errors.append(
            f"{prefix}: 'meal' ({meal!r}) must be one of {sorted(ALLOWED_MEALS)}."
        )

    confidence = row.get("confidence")
    if not isinstance(confidence, str) or confidence not in ALLOWED_CONFIDENCE:
        errors.append(
            f"{prefix}: 'confidence' ({confidence!r}) must be one of {sorted(ALLOWED_CONFIDENCE)}."
        )

    if errors:
        return None, errors

    amt_val = float(amount)
    kcal_val = int(float(calories))
    p_val, c_val, f_val = macros["protein"], macros["carbs"], macros["fat"]

    # Mass ceiling check for gram-based rows (0.5g rounding tolerance)
    if unit == "g" and (p_val + c_val + f_val) > amt_val + 0.5:
        errors.append(
            f"{prefix} ({ingredient_clean!r}): mass ceiling violated: "
            f"protein + carbs + fat ({p_val + c_val + f_val:.1f}g) > amount ({amt_val}g)."
        )

    # Thermodynamic Atwater balance check
    is_alcohol = bool(row.get("alcohol", False)) or bool(ALCOHOL_KEYWORDS.search(ingredient_clean))
    abv_pct = row.get("abv_pct")
    if abv_pct is None:
        abv_match = ABV_RE.search(ingredient_clean)
        if abv_match:
            abv_pct = float(abv_match.group(1))

    atwater_macros = 4.0 * p_val + 4.0 * c_val + 9.0 * f_val
    if is_alcohol:
        if _is_plain_number(abv_pct) and unit == "ml":
            ethanol_kcal = amt_val * (float(abv_pct) / 100.0) * 0.789 * 7.0
            expected_kcal = atwater_macros + ethanol_kcal
            tolerance = max(15.0, 0.20 * max(float(kcal_val), 1.0))
            if abs(kcal_val - expected_kcal) > tolerance:
                errors.append(
                    f"{prefix} ({ingredient_clean!r}): alcohol calorie mismatch: "
                    f"calories={kcal_val} vs expected ~{expected_kcal:.1f} kcal (tolerance ±{tolerance:.1f})."
                )
    else:
        tolerance = max(15.0, 0.15 * max(float(kcal_val), 1.0))
        if abs(kcal_val - atwater_macros) > tolerance:
            errors.append(
                f"{prefix} ({ingredient_clean!r}): Atwater check failed: "
                f"calories={kcal_val} vs 4P+4C+9F={atwater_macros:.1f} "
                f"(diff {abs(kcal_val - atwater_macros):.1f} exceeds ±{tolerance:.1f} kcal)."
            )

    if errors:
        return None, errors

    normalized = {
        "date": norm_date,
        "ingredient": ingredient_clean,
        "amount": int(amt_val) if amt_val.is_integer() else round(amt_val, 2),
        "unit": unit,
        "calories": kcal_val,
        "protein": p_val,
        "carbs": c_val,
        "fat": f_val,
        "meal": meal,
        "confidence": confidence,
    }
    return normalized, []


def _sum_rows(rows: list[dict[str, Any]]) -> dict[str, int | float]:
    return {
        "calories": int(sum(int(r["calories"]) for r in rows)),
        "protein": round(sum(float(r["protein"]) for r in rows), 1),
        "carbs": round(sum(float(r["carbs"]) for r in rows), 1),
        "fat": round(sum(float(r["fat"]) for r in rows), 1),
    }


def _render_markdown_table(rows: list[dict[str, Any]]) -> str:
    headers = [
        "date",
        "ingredient",
        "amount",
        "unit",
        "calories",
        "protein",
        "carbs",
        "fat",
        "meal",
        "confidence",
    ]
    lines = [
        "| " + " | ".join(headers) + " |",
        "|" + "|".join(["---"] * len(headers)) + "|",
    ]
    for r in rows:
        amt_str = _fmt_num(float(r["amount"]))
        lines.append(
            f"| {r['date']} | {r['ingredient']} | {amt_str} | {r['unit']} | "
            f"{r['calories']} | {r['protein']:.1f} | {r['carbs']:.1f} | {r['fat']:.1f} | "
            f"{r['meal']} | {r['confidence']} |"
        )
    return "\n".join(lines)


def _load_json_rows(source: str) -> list[dict[str, Any]]:
    if source == "-":
        raw = sys.stdin.read()
    else:
        raw = Path(source).read_text(encoding="utf-8")
    parsed = json.loads(raw)
    if isinstance(parsed, dict):
        return [parsed]
    if isinstance(parsed, list):
        return parsed
    raise ValueError("Input JSON must be a row object or list of row objects.")


def cmd_scale(args: argparse.Namespace) -> int:
    try:
        result = scale_macros(
            base_amount=args.base_amount,
            amount=args.amount,
            calories=args.calories,
            protein=args.protein,
            carbs=args.carbs,
            fat=args.fat,
        )
    except ValueError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    print(json.dumps(result, indent=2))
    return 0


def cmd_validate(args: argparse.Namespace) -> int:
    try:
        candidate_rows = _load_json_rows(args.input)
        prior_rows = _load_json_rows(args.prior_rows) if args.prior_rows else []
    except Exception as exc:
        print(f"ERROR: Failed to parse input JSON: {exc}", file=sys.stderr)
        return 1

    if not candidate_rows:
        print("ERROR: At least one candidate row is required.", file=sys.stderr)
        return 1

    normalized_candidates: list[dict[str, Any]] = []
    all_errors: list[str] = []
    for idx, row in enumerate(candidate_rows, start=1):
        norm, errs = validate_food_row(row, idx)
        if errs:
            all_errors.extend(errs)
        elif norm is not None:
            normalized_candidates.append(norm)

    normalized_prior: list[dict[str, Any]] = []
    for idx, row in enumerate(prior_rows, start=1):
        norm, errs = validate_food_row(row, idx)
        if errs:
            all_errors.extend([f"[Prior] {e}" for e in errs])
        elif norm is not None:
            normalized_prior.append(norm)

    if all_errors:
        for err in all_errors:
            print(f"ERROR: {err}", file=sys.stderr)
        return 1

    target_date = args.date or normalized_candidates[0]["date"]
    meal_totals = _sum_rows(normalized_candidates)
    same_day_rows = [
        r for r in (*normalized_prior, *normalized_candidates) if r["date"] == target_date
    ]
    daily_totals = _sum_rows(same_day_rows)

    summary_line = (
        f"Meal total: {meal_totals['calories']} kcal "
        f"({meal_totals['protein']:.1f}g P | {meal_totals['carbs']:.1f}g C | {meal_totals['fat']:.1f}g F) — "
        f"Daily total ({target_date}): {daily_totals['calories']} kcal "
        f"({daily_totals['protein']:.1f}g P | {daily_totals['carbs']:.1f}g C | {daily_totals['fat']:.1f}g F)"
    )

    output = {
        "valid": True,
        "target_date": target_date,
        "rows": normalized_candidates,
        "meal_total": meal_totals,
        "daily_total": daily_totals,
        "markdown_table": _render_markdown_table(normalized_candidates),
        "summary_line": summary_line,
    }
    print(json.dumps(output, indent=2))
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Scale macros and validate Food Log rows before writing to Google Sheets."
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    scale_p = subparsers.add_parser(
        "scale",
        help="Linearly scale calories and macros from base_amount (or batch yield) to consumed amount.",
    )
    scale_p.add_argument("--base-amount", type=float, required=True, help="Reference base_amount or total recipe yield (> 0).")
    scale_p.add_argument("--amount", type=float, required=True, help="Consumed amount (> 0).")
    scale_p.add_argument("--calories", type=float, required=True, help="Reference calories for base_amount.")
    scale_p.add_argument("--protein", type=float, required=True, help="Reference protein (g) for base_amount.")
    scale_p.add_argument("--carbs", type=float, required=True, help="Reference carbs (g) for base_amount.")
    scale_p.add_argument("--fat", type=float, required=True, help="Reference fat (g) for base_amount.")
    scale_p.set_defaults(func=cmd_scale)

    val_p = subparsers.add_parser(
        "validate",
        help="Validate candidate Food Log rows (JSON file or '-' for stdin) and compute meal/daily totals.",
    )
    val_p.add_argument(
        "--input",
        required=True,
        help="Path to JSON file containing candidate row(s), or '-' to read from stdin.",
    )
    val_p.add_argument(
        "--prior-rows",
        help="Optional path to JSON file containing existing Food Log rows for daily-total aggregation.",
    )
    val_p.add_argument(
        "--date",
        help="Optional YYYY/MM/DD date override for daily-total filtering (defaults to first candidate row's date).",
    )
    val_p.set_defaults(func=cmd_validate)

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    return int(args.func(args))


if __name__ == "__main__":
    sys.exit(main())
