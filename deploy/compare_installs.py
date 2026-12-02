"""Check that two installs of the project show the same data and dashboards.

Used for the reproducibility test (docs/reproducibility_test.md): a fresh clone
built from scratch is compared with the reference install, or with the
university servers.

    # 1. snapshot each install (from the etl folder, with that install's .env)
    cd etl
    ..\\.venv\\Scripts\\python.exe ..\\deploy\\compare_installs.py snapshot ..\\.env  <folder A>
    ..\\.venv\\Scripts\\python.exe ..\\deploy\\compare_installs.py snapshot ..\\.env.apss <folder B> --no-db

    # 2. record what every chart shows in the browser (optional, needs Node + Chrome)
    node ..\\deploy\\capture_dashboards.js ..\\.env <folder A>

    # 3. compare
    ..\\.venv\\Scripts\\python.exe ..\\deploy\\compare_installs.py compare <folder A> <folder B>

snapshot writes db.json:
  - database: for each table and view in the `public` and `warehouse` schemas,
    its row count and an md5 of all its rows (sorted), so two databases match
    only if every value matches;
  - Superset: for each Windsor dashboard (slug `windsor-*`), its tabs, native
    filters and charts (by name, since ids differ between servers).
capture_dashboards.js writes charts.json: an md5 of the data each chart
received in the browser, on every tab. Nothing is written to either install.
"""

import json
import os
import sys
from pathlib import Path

from dotenv import dotenv_values

SCHEMAS = ("public", "warehouse")
SHARED_PREFIX = "Windsor Housing | "  # names on the university's shared Superset carry this prefix


def _name(n: str) -> str:
    return n.removeprefix(SHARED_PREFIX)


def snapshot(env_file: str, out_dir: str, with_db: bool = True) -> None:
    """Write <out_dir>/db.json for the install described by env_file."""
    os.environ.update({k: v for k, v in dotenv_values(env_file).items() if v})
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "etl"))
    from setup_superset_dashboard import SUPERSET_URL, get_session  # imported here: it reads the env on import

    snap = {"superset_url": SUPERSET_URL, "db": {}, "dashboards": {}}
    if with_db:
        import psycopg2

        conn = psycopg2.connect(
            host=os.environ.get("POSTGRES_HOST", "localhost"),
            port=os.environ.get("POSTGRES_PORT", "5432"),
            dbname=os.environ["POSTGRES_DB"],
            user=os.environ["POSTGRES_USER"],
            password=os.environ["POSTGRES_PASSWORD"],
        )
        conn.set_session(readonly=True, autocommit=True)
        cur = conn.cursor()
        cur.execute(
            "select table_schema, table_name, table_type from information_schema.tables "
            "where table_schema = any(%s) order by 1, 2",
            (list(SCHEMAS),),
        )
        for schema, name, kind in cur.fetchall():
            cur.execute(
                f'select count(*), md5(coalesce(string_agg(t::text, \'|\' order by t::text), \'\')) '
                f'from "{schema}"."{name}" t'
            )
            rows, digest = cur.fetchone()
            snap["db"][f"{schema}.{name}"] = {"type": kind, "rows": rows, "md5": digest}
        conn.close()

    session, headers = get_session()
    listing = session.get(f"{SUPERSET_URL}/api/v1/dashboard/", headers=headers,
                          params={"q": json.dumps({"page_size": 100})}).json()["result"]
    for d in listing:
        slug = d.get("slug") or ""
        if not slug.startswith("windsor-"):
            continue
        full = session.get(f"{SUPERSET_URL}/api/v1/dashboard/{d['id']}", headers=headers).json()["result"]
        pos = json.loads(full.get("position_json") or "{}")
        meta = json.loads(full.get("json_metadata") or "{}")
        charts = session.get(f"{SUPERSET_URL}/api/v1/dashboard/{d['id']}/charts", headers=headers).json()["result"]
        snap["dashboards"][slug] = {
            "title": _name(d["dashboard_title"]),
            "tabs": [v["meta"].get("text") for v in pos.values() if isinstance(v, dict) and v.get("type") == "TAB"],
            "filters": sorted(f.get("name", "") for f in meta.get("native_filter_configuration", [])),
            "charts": {_name(c["slice_name"]): c.get("form_data", {}).get("viz_type") for c in charts},
        }

    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    (out / "db.json").write_text(json.dumps(snap, indent=1, sort_keys=True), encoding="utf-8")
    n_charts = sum(len(v["charts"]) for v in snap["dashboards"].values())
    print(f"{len(snap['db'])} tables and views, {len(snap['dashboards'])} dashboards, {n_charts} charts -> {out / 'db.json'}")


def compare(a_dir: str, b_dir: str) -> int:
    """Print what differs between two snapshots; return the number of differences."""
    a = json.loads((Path(a_dir) / "db.json").read_text(encoding="utf-8"))
    b = json.loads((Path(b_dir) / "db.json").read_text(encoding="utf-8"))
    problems = 0

    if a["db"] and b["db"]:
        print("== Database ==")
        for schema in SCHEMAS:
            names = sorted(k for k in set(a["db"]) | set(b["db"]) if k.startswith(schema + "."))
            same = [k for k in names if a["db"].get(k) == b["db"].get(k)]
            print(f"{schema:10} {len(same)}/{len(names)} tables and views identical")
            for k in names:
                if a["db"].get(k) != b["db"].get(k):
                    problems += 1
                    print(f"  DIFF {k}: {a['db'].get(k)} vs {b['db'].get(k)}")

    print("\n== Dashboards ==")
    for slug in sorted(set(a["dashboards"]) | set(b["dashboards"])):
        x, y = a["dashboards"].get(slug), b["dashboards"].get(slug)
        if not x or not y:
            problems += 1
            print(f"MISSING {slug} in {'first' if not x else 'second'}")
            continue
        checks = {"tabs": x["tabs"] == y["tabs"], "filters": x["filters"] == y["filters"],
                  "charts": x["charts"] == y["charts"]}
        problems += sum(not ok for ok in checks.values())
        print(f"{slug:18} {len(x['tabs'])} tabs, {len(x['filters'])} filters, {len(x['charts'])} charts: "
              + ", ".join(f"{k} {'same' if ok else 'DIFFERENT'}" for k, ok in checks.items()))
        if not checks["charts"]:
            print("   only in first: ", sorted(set(x["charts"]) - set(y["charts"])))
            print("   only in second:", sorted(set(y["charts"]) - set(x["charts"])))

    ca, cb = Path(a_dir) / "charts.json", Path(b_dir) / "charts.json"
    if ca.exists() and cb.exists():
        print("\n== Chart data in the browser ==")
        A, B = json.loads(ca.read_text(encoding="utf-8")), json.loads(cb.read_text(encoding="utf-8"))
        total = same = 0
        for slug in sorted(A["result"]):
            da = {_name(k): v for k, v in A["result"][slug]["data"].items()}
            db = {_name(k): v for k, v in B["result"].get(slug, {"data": {}})["data"].items()}
            names = set(da) | set(db)
            ok = [n for n in names if da.get(n) and db.get(n) and da[n]["md5"] == db[n]["md5"]]
            total += len(names)
            same += len(ok)
            print(f"{slug:18} {len(ok)}/{len(names)} charts show identical data")
            for n in sorted(names - set(ok)):
                print(f"  DIFF {n}: {da.get(n)} vs {db.get(n)}")
        problems += total - same
        print(f"All dashboards: {same}/{total} charts identical. "
              f"Chart errors on screen: {len(A['errors'])} and {len(B['errors'])}")
        problems += len(A["errors"]) + len(B["errors"])

    print(f"\n{'MATCH' if problems == 0 else f'{problems} difference(s)'}")
    return problems


if __name__ == "__main__":
    if len(sys.argv) >= 4 and sys.argv[1] == "snapshot":
        snapshot(sys.argv[2], sys.argv[3], with_db="--no-db" not in sys.argv)
    elif len(sys.argv) == 4 and sys.argv[1] == "compare":
        sys.exit(1 if compare(sys.argv[2], sys.argv[3]) else 0)
    else:
        print(__doc__)
        sys.exit(2)
