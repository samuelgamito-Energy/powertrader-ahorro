"""Genera 25 calculadoras Hugo con fechas aleatorias (2-5 días) y lote para Google Sheets."""

import datetime as dt
import json
import random
from pathlib import Path
import yaml


def main() -> None:
    """Genera Markdown escalonado en content/calculadoras y JSON para Google Sheets."""
    repo_dir = Path(__file__).resolve().parent.parent
    data_path = repo_dir / "data" / "electrodomesticos.json"
    out_dir = repo_dir / "content" / "calculadoras"
    out_dir.mkdir(parents=True, exist_ok=True)

    items = json.loads(data_path.read_text(encoding="utf-8"))

    index_frontmatter = {
        "title": "Calculadoras de Consumo Eléctrico por Electrodoméstico",
        "date": "2026-12-26T12:00:00+01:00",
        "description": (
            "Calcula cuántos kWh y euros gasta cada electrodoméstico al mes y al año en España "
            "(tarifa 2.0TD) y descubre cuánto ahorras moviendo su uso a horas valle o solares."
        ),
        "type": "calculadoras",
    }
    index_md = (
        "---\n"
        + yaml.safe_dump(index_frontmatter, allow_unicode=True, sort_keys=False)
        + "---\n\n"
        "Selecciona un electrodoméstico para abrir su calculadora preconfigurada con su potencia "
        "media real en España y comparar el coste entre tramo **Valle**, **Llano** y **Punta**.\n"
    )
    (out_dir / "_index.md").write_text(index_md, encoding="utf-8")

    rng = random.Random(20261226)
    current_date = dt.date(2026, 12, 27)
    sheet_rows = []

    for idx, item in enumerate(items, start=8):
        if idx > 8:
            step_days = rng.choice([2, 3, 4, 5])
            current_date = current_date + dt.timedelta(days=step_days)

        publish_iso = f"{current_date.isoformat()}T08:00:00+01:00"
        linkedin_date = (current_date + dt.timedelta(days=1)).isoformat()

        frontmatter = {
            "title": item["titulo_seo"],
            "date": publish_iso,
            "description": item["descripcion_seo"],
            "slug": item["slug"],
            "type": "calculadoras",
            "nombre": item["nombre"],
            "potencia_w": item["potencia_w"],
            "horas_dia": item["horas_dia"],
            "dias_mes": item["dias_mes"],
            "mejor_tramo": item["mejor_tramo"],
            "consejo": item["consejo"],
            "afiliado_titulo": item["afiliado_titulo"],
            "afiliado_texto": item["afiliado_texto"],
            "afiliado_cta": item["afiliado_cta"],
            "afiliado_url": item["afiliado_url"],
            "faq": item["faq"],
        }
        md_content = (
            "---\n"
            + yaml.safe_dump(frontmatter, allow_unicode=True, sort_keys=False)
            + "---\n"
        )
        (out_dir / f"{item['slug']}.md").write_text(md_content, encoding="utf-8")

        kwh_dia = round((item["potencia_w"] * item["horas_dia"]) / 1000.0, 2)
        kwh_mes = round(kwh_dia * item["dias_mes"], 1)
        url = f"https://ahorro.powertrader.es/calculadoras/{item['slug']}/"
        post_text = (
            f"¿Cuánto consume realmente un {item['nombre'].lower()} al mes en España?\n\n"
            f"Con una potencia típica de {item['potencia_w']} W ({kwh_mes} kWh/mes estimados), "
            f"la diferencia entre usarlo en hora punta o en tramo {item['mejor_tramo'].lower()} "
            f"se nota directamente en tu factura 2.0TD.\n\n"
            f"{item['consejo']}\n\n"
            f"Calcula tu caso exacto (en €/día, €/mes y €/año) gratis aquí:"
        )
        sheet_rows.append([
            str(idx),
            f"Calculadora: {item['nombre']}",
            post_text,
            url,
            "PENDIENTE",
            "",
            linkedin_date,
        ])

    scratch_batch = Path(
        r"C:\Users\SAMUEL\.gemini\antigravity\brain\7c7eae0f-d66d-478d-93ba-c01ca6480f5c\scratch\linkedin_calculadoras_batch.json"
    )
    batch_payload = [
        {
            "op": "write",
            "range": "Hoja 1!G1",
            "data": [["Fecha_Objetivo"]],
        },
        {
            "op": "write",
            "range": "Hoja 1!G6:G8",
            "data": [["2026-12-27"], ["2026-12-29"], ["2026-12-31"]],
        },
        {
            "op": "write",
            "range": f"Hoja 1!A9:G{8 + len(sheet_rows)}",
            "data": sheet_rows,
        },
    ]
    scratch_batch.write_text(json.dumps(batch_payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Generadas {len(items)} calculadoras hasta {current_date.isoformat()} y batch en {scratch_batch}")


if __name__ == "__main__":
    main()
