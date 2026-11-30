"""Pruebas automáticas de AVATAR en modo demostración.
Recorre todos los roles y pestañas (escritorio y móvil) y falla si hay errores de JavaScript.
También prueba la plantilla CSV, la matrícula masiva, el informe MEP y los derechos de datos.
Uso local: pip install playwright && playwright install chromium && python3 tests/e2e_smoke.py
"""
import asyncio, json, os, subprocess, sys, tempfile, time
from playwright.async_api import async_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = 8790
URL = f"http://localhost:{PORT}/index.html?demo"
fallos = []

def check(cond, msg):
    print(("OK   " if cond else "FALLA"), msg)
    if not cond: fallos.append(msg)

async def main():
    srv = subprocess.Popen([sys.executable, "-m", "http.server", str(PORT), "-d", ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1)
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch()
            for vw in [(1280, 900), (390, 844)]:
                ctx = await b.new_context(viewport={"width": vw[0], "height": vw[1]}, accept_downloads=True)
                pg = await ctx.new_page(); errs = []
                pg.on("pageerror", lambda e: errs.append(str(e)))
                await pg.goto(URL); await pg.wait_for_timeout(1500)
                users = await pg.evaluate("[...document.querySelectorAll('#uSel option')].map(o=>o.value)")
                check(len(users) >= 5, f"{vw[0]}px: hay usuarios de demostración para todos los roles ({len(users)})")
                for uid in users:
                    await pg.select_option("#uSel", uid); await pg.wait_for_timeout(400)
                    tabs = await pg.evaluate("[...document.querySelectorAll('#tabs a')].filter(a=>!a.hidden).map(a=>a.getAttribute('href').slice(1))")
                    for t in tabs:
                        errs.clear()
                        await pg.evaluate(f"location.hash='{t}'"); await pg.wait_for_timeout(350)
                        if errs: check(False, f"{vw[0]}px {uid} #{t}: {errs[0]}")
                check(True, f"{vw[0]}px: recorrido de roles y pestañas")
                await ctx.close()

            ctx = await b.new_context(viewport={"width": 1280, "height": 900}, accept_downloads=True)
            pg = await ctx.new_page(); errs = []
            pg.on("pageerror", lambda e: errs.append(str(e)))
            await pg.goto(URL); await pg.wait_for_timeout(1500)
            await pg.select_option("#uSel", "u-admin"); await pg.evaluate("location.hash='centros'"); await pg.wait_for_timeout(400)
            await pg.evaluate("document.querySelector('#bulkBox details').open=true")
            async with pg.expect_download() as d: await pg.click("#bulkTemplate")
            tpl = open(await (await d.value).path(), encoding="utf-8").read()
            check(tpl.lstrip("﻿").startswith("nombre,edad,correo_encargado"), "plantilla CSV descargable con encabezados")
            f = tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False, encoding="utf-8")
            f.write('nombre,edad,correo_encargado\n"Pérez, Ana",10,\nLuis Mora,9,papa@correo.com\nMal,30,\n'); f.close()
            await pg.set_input_files("#bulkFile", f.name); await pg.click("#bulkPreview"); await pg.wait_for_timeout(300)
            check("2 filas válidas" in await pg.inner_text("#bulkStatus"), "CSV con comas entre comillas y edad inválida")
            await pg.click("#bulkCommit"); await pg.wait_for_timeout(500)
            check("Luis Mora" in await pg.inner_text("#bulkInvites"), "códigos de invitación para encargados")
            await pg.evaluate("location.hash='panel'"); await pg.wait_for_timeout(400)
            await pg.evaluate("window.print=()=>{window.__rep=document.getElementById('reportPrint').innerText}")
            await pg.click("#reportPdf")
            rep = await pg.evaluate("window.__rep||''")
            check("Ejecución del programa del MEP" in rep and "Dirección del centro" in rep, "informe PDF con tabla MEP y firmas")
            await pg.select_option("#uSel", "u-tutor"); await pg.evaluate("location.hash='perfiles'"); await pg.wait_for_timeout(500)
            await pg.click("#pList [data-k]"); await pg.wait_for_timeout(300)
            await pg.evaluate("document.getElementById('rightsBox').open=true")
            async with pg.expect_download() as d: await pg.click("#rDownload")
            data = json.load(open(await (await d.value).path(), encoding="utf-8"))
            check("estudiante" in data and "estaciones" in data, "descarga de datos del estudiante (JSON)")
            await pg.evaluate("window.print=()=>{window.__rep=document.getElementById('reportPrint').innerText}")
            await pg.click("#fullReport"); await pg.wait_for_timeout(1500)
            rep2 = await pg.evaluate("window.__rep||''")
            check("Crecimiento" in rep2 and "Habilidades motrices" in rep2 and "Recomendaciones" in rep2, "informe completo del estudiante (crecimiento, habilidades, recomendaciones)")
            await pg.click("#rDelete"); await pg.click("#rYes"); await pg.wait_for_timeout(300)
            await pg.select_option("#uSel", "u-admin"); await pg.evaluate("location.hash='usuarios'"); await pg.wait_for_timeout(400)
            check(await pg.locator("[data-req-ok]").count() == 1, "el administrador ve la solicitud de eliminación")
            await pg.click("#navInstall"); await pg.wait_for_timeout(300)
            check(await pg.evaluate("document.getElementById('installGuide').open"), "botón Instalar app muestra instrucciones")
            await pg.click("#instClose")
            check(not errs, "sin errores de JavaScript en pruebas funcionales" + (": " + errs[0] if errs else ""))
            await b.close()
    finally:
        srv.kill()
    print(f"\n{len(fallos)} fallos")
    sys.exit(1 if fallos else 0)

asyncio.run(main())
