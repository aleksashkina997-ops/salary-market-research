#!/usr/bin/env python3
"""Коридор вилок по уровням из CSV с вакансиями. Один запуск = один рынок и одна валюта.

Обязательные колонки:
  title, company, url
  level    реальный уровень по задачам (middle, senior, lead...)
  similar  yes / no: похожа ли на нашу роль по задачам, уровню и рынку
  low,high границы вилки числом, как в вакансии
  mult     окладов в году: 12, 12.96, 13.92; для годовой суммы 1
  source   employer (назвал работодатель) или estimate (оценка сайта)
Необязательные:
  hours    часов в неделю, на которые указана сумма (по умолчанию 40)
  fx       единиц валюты за 1 единицу валюты отчёта (по умолчанию 1)
  contract employment (по умолчанию), b2b, net
  stated_level  уровень из тайтла;  equity, bonus, remote: yes / no / пусто

В расчёт идут similar=yes + employer + employment с обеими границами и ссылкой.
Каждая компания даёт один голос. Меньше 5 компаний: медианы нет, только разброс.
Запуск: python salary_stats.py vacancies.csv [--budget 80000] [--level senior]
"""
import argparse, csv, math, sys
from statistics import median

NEED = ["title", "company", "url", "level", "similar", "low", "high", "mult", "source"]
MIN_K = 5

def num(x):
    x = (x or "").replace(" ", "").replace("\u00a0", "").replace(",", ".")
    if not x: return None
    v = float(x)
    if not math.isfinite(v) or v <= 0: raise ValueError
    return v

def k(x): return f"{x/1000:.1f}k"

def load(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        rd = csv.DictReader(f); rows = list(rd); cols = rd.fieldnames or []
    miss = [c for c in NEED if c not in cols]
    if miss: sys.exit("Нет колонок: " + ", ".join(miss))
    used, skipped, seen = [], [], set()
    for i, r in enumerate(rows, 2):
        r = {a: (b or "").strip() for a, b in r.items() if a}
        name = f"{r['title']} · {r['company']}"
        try:
            lo, hi, m = num(r["low"]), num(r["high"]), num(r["mult"])
            fx, hrs = num(r.get("fx")) or 1, num(r.get("hours")) or 40
        except ValueError:
            skipped.append((name, f"строка {i}: число не читается")); continue
        why = None
        if r["similar"].lower() != "yes": why = "не похожа на роль"
        elif r["source"].lower() != "employer": why = "оценка сайта, не работодатель"
        elif (r.get("contract") or "employment").lower() != "employment": why = f"другой договор: {r['contract']}"
        elif not (r["url"] and r["company"] and r["level"]): why = "нет ссылки, компании или уровня"
        elif lo is None or hi is None: why = "нет одной из границ вилки"
        elif not m: why = "нет множителя"
        elif lo > hi: why = "нижняя граница больше верхней"
        elif r["url"].lower() in seen: why = "дубль ссылки"
        if why: skipped.append((name, why)); continue
        seen.add(r["url"].lower()); c = m * 40 / hrs / fx
        used.append(dict(r, name=name, lo=lo*c, hi=hi*c, mid=(lo+hi)/2*c, level=r["level"].lower(), co=r["company"].casefold()))
    return rows, used, skipped

def by_company(g):
    cos = {}
    for u in g: cos.setdefault(u["co"], []).append(u)
    return [(median(u["lo"] for u in c), median(u["hi"] for u in c)) for c in cos.values()]

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("csv"); ap.add_argument("--budget", type=float); ap.add_argument("--level")
    a = ap.parse_args()
    rows, used, skipped = load(a.csv)
    print(f"В расчёте {len(used)} из {len(rows)} вакансий. Всё в gross за год, 40 часов.\n")
    levels = {}
    for u in used: levels.setdefault(u["level"], []).append(u)
    order = sorted(levels, key=lambda l: median(u["mid"] for u in levels[l]))
    if order:
        print("| Уровень | Вакансий | Компаний | Разброс | Центральный коридор | Надёжность |")
        print("| --- | --- | --- | --- | --- | --- |")
    band = {}
    for lv in order:
        g = levels[lv]; c = by_company(g); n = len(c)
        if n >= MIN_K: band[lv] = (median(x[0] for x in c), median(x[1] for x in c))
        cor = f"{k(band[lv][0])}–{k(band[lv][1])}" if lv in band else "не считаю"
        rel = "мало данных, смотри вакансии" if n < MIN_K else "предварительно" if n < 10 else "рабочая"
        print(f"| {lv} | {len(g)} | {n} | {k(min(u['lo'] for u in g))}–{k(max(u['hi'] for u in g))} | {cor} | {rel} |")
    for lv in order:
        g = levels[lv]
        if lv not in band:
            print(f"\n{lv}, вакансии по возрастанию:")
            for u in sorted(g, key=lambda u: u["mid"]): print(f"- {u['name']}: {k(u['lo'])}–{k(u['hi'])}")
            continue
        mid = sum(band[lv]) / 2
        off = sorted(((u, u["mid"]/mid-1) for u in g), key=lambda t: t[1])
        odd = [(u, d) for u, d in off if d <= -.10 or d >= .15]
        if odd:
            print(f"\n{lv}, проверить причину (ниже на 10%+ или выше на 15%+):")
            for u, d in odd: print(f"- {u['name']}: {k(u['lo'])}–{k(u['hi'])}, {d:+.0%}")
        for f, t in (("equity", "опционы"), ("bonus", "бонус"), ("remote", "удалёнка")):
            if not any(u.get(f) for u in g): continue
            out = []
            cos = {}  # одна компания = один голос
            for u in g: cos.setdefault(u["co"], []).append(u)
            pts = [(median(u["mid"] for u in c), [(u.get(f) or "").lower() for u in c]) for c in cos.values()]
            for label, side in (("ниже середины", [v for m, v in pts if m < mid]), ("выше", [v for m, v in pts if m > mid])):
                yes = sum("yes" in v for v in side); unk = sum("yes" not in v and "no" not in v for v in side)
                out.append(f"{label}: {yes} из {len(side)} компаний" + (f" (не указано у {unk})" if unk else ""))
            print(f"- {lv}, {t}: " + "; ".join(out))
    diff = [u for u in used if u.get("stated_level") and u["stated_level"].lower() != u["level"]]
    if diff:
        print("\nТайтл не совпал с уровнем:")
        for u in diff: print(f"- {u['name']}: написано {u['stated_level']}, на деле {u['level']}")
    if a.budget:
        lv = (a.level or "").lower(); print()
        if lv not in levels: print("Бюджет не сравнила: укажи --level из таблицы.")
        else:
            c = by_company(levels[lv]); ok = sum(x[0] <= a.budget for x in c); top = sum(x[1] <= a.budget for x in c)
            pos = ""
            if lv in band:
                lo, hi = band[lv]; pos = "ниже коридора" if a.budget < lo else "выше коридора" if a.budget > hi else "внутри коридора"
                pos = f"Бюджет {k(a.budget)} {pos} {k(lo)}–{k(hi)}. "
            print(f"{pos}Бюджет {k(a.budget)} дотягивается до низа вилки у {ok} из {len(c)} компаний, перекрывает верх у {top} из {len(c)}.")
    if skipped:
        print("\nНе вошли в расчёт:")
        for n, w in skipped: print(f"- {n}: {w}")

if __name__ == "__main__": main()
