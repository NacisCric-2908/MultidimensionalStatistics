"""Construye presentacion_final.html (6 láminas 16:9) para la entrega final (corte 3).

Las seis láminas de la guía: 1 el problema · 2 el hallazgo con su cifra · 3 un número o varios ·
4 qué hay detrás (PCFA y PF) · 5 la recomendación · 6 lo que no sabemos.

Las gráficas (carpeta graficas/) las genera graficas.R con los mismos objetos del informe:
  Rscript graficas.R   (antes de construir)

Todas las cifras salen del informe ../analisis_synthetic_credit_card.html (Módulos 16, 17, 18,
18-B, «Lo que no sabemos todavía» y «Lo que le recomendamos»). Si el informe cambia, se actualizan
aquí.

Para el PDF (sirve igual brave-browser en lugar de google-chrome):
  google-chrome --headless --disable-gpu --no-pdf-header-footer \
      --print-to-pdf=presentacion_final.pdf presentacion_final.html
"""
from pathlib import Path

AQUI = Path(__file__).resolve().parent
TOTAL = 6
AZUL, NARANJA, GRIS = "#2E6FA8", "#E8833A", "#C3CAD4"


def lamina(n, titulo, cuerpo, oscura=False, antetitulo=""):
    clase = "slide oscura" if oscura else "slide"
    ante = f'<div class="tag">{antetitulo}</div>' if antetitulo else ""
    return f"""
<section class="{clase}">
  {ante}<h1>{titulo}</h1>
  <div class="cuerpo">{cuerpo}</div>
  <div class="pag">{n} / {TOTAL}</div>
</section>"""


def icono(nombre):
    trazos = {
        "banco": '<path d="M4 20h16M5 17V10M9 17V10M15 17V10M19 17V10M3 9l9-5 9 5z"/>',
        "lista": '<path d="M9 6h11M9 12h11M9 18h11"/><circle cx="4.5" cy="6" r="1.3"/><circle cx="4.5" cy="12" r="1.3"/><circle cx="4.5" cy="18" r="1.3"/>',
        "alerta": '<path d="M12 3l10 18H2z"/><path d="M12 10v5M12 18v.5"/>',
    }
    return f'<svg viewBox="0 0 24 24" class="ico">{trazos[nombre]}</svg>'


def es(x, d=1):
    return f"{x:,.{d}f}".replace(",", "X").replace(".", ",").replace("X", ".")


# Cifras del informe
TARJETAS = [("Basic", 66, 20.3), ("Silver", 227, 21.1), ("Gold", 519, 20.7), ("Platinum", 1054, 18.0), ("Signature", 4094, 17.5)]
ETA_CAPACIDAD, ETA_PUNTAJE = 53, 0.2

# ------------------------------------------------------------------ 1. El problema
escalera = "".join(
    f'<div class="esc"><i style="height:{70 + k * 62}px"></i><span>{t}</span></div>' for k, (t, _, _) in enumerate(TARJETAS))
s1 = f"""
<section class="slide oscura portada">
  <div class="izq">
    <div class="marca">Gerencia de Riesgo de Crédito · 50.000 tarjetas</div>
    <h1 class="gigante">¿Más rico,<br>más seguro?</h1>
    <p class="sub">El banco sube cupos y asciende tarjetas según el ingreso, y vigila sobre todo a los clientes pequeños.</p>
    <div class="items">
      <div>{icono("lista")}<div><b>Lo que decide</b><span>A quién subir el cupo, a quién ascender de tarjeta y a quién llamar cada mes antes de que caiga en mora.</span></div></div>
      <div>{icono("alerta")}<div><b>Lo que le cuesta equivocarse</b><span>₹3.278 millones, el 21,6 % de todo el saldo de la cartera, están en clientes con puntaje bajo. Si los busca donde no están, no los ve.</span></div></div>
      <div>{icono("banco")}<div><b>Lo que le vendemos</b><span>Un diagnóstico de dónde está el riesgo. No una predicción: no hay datos de mora.</span></div></div>
    </div>
    <div class="equipo">Equipo 02 · Oscar Contreras · Juan Pablo Sarmiento · Steven Navarro · Juan Diego Grajales</div>
  </div>
  <div class="der"><div class="escalera">{escalera}</div><div class="leyenda">Cada tarjeta, más cupo que la anterior</div></div>
  <div class="pag">1 / {TOTAL}</div>
</section>"""

# ------------------------------------------------------------------ 2. El hallazgo
barras_tarjeta = "".join(
    f'<div class="cb"><span class="cbr">{es(r)}</span><i class="cbbar" style="height:{r * 14:.0f}px"></i>'
    f'<span class="cbt">{t}</span></div>' for t, _, r in TARJETAS)
s2 = lamina(2, "La tarjeta dice cuánto gasta el cliente, no cómo paga",
            f"""<div class="fila centro">
      <div class="col">
        <div class="dato"><b class="naranja">0,2</b><span>de cada 100 partes de las diferencias de puntaje se explican por la tarjeta.</span></div>
        <div class="dato"><b class="azul">{ETA_CAPACIDAD}</b><span>de cada 100 partes de las diferencias de capacidad, sí.</span></div>
      </div>
      <div class="col ancha"><div class="ct">Cada caja: la mitad central de los clientes de esa tarjeta</div>
        <img class="graf" src="graficas/g_tarjeta.png" alt="Capacidad y puntaje por tipo de tarjeta">
        <p class="pie">En cada tarjeta, entre 17 y 21 de cada 100 clientes tienen el peor puntaje. Con la ficha de riesgo, adivinar la tarjeta sale igual que al azar (34 de cada 100).</p></div>
    </div>""", oscura=True, antetitulo="Lo que muestran los datos")

# ------------------------------------------------------------------ 3. Un número o varios
gente = "".join(
    f'<svg viewBox="0 0 40 80" class="persona p-chica"><circle cx="20" cy="13" r="11" fill="{c}" stroke="{c}" stroke-width="3"/>'
    f'<path d="M4 76 V44 Q4 29 20 29 Q36 29 36 44 V76 Z" fill="{c}" stroke="{c}" stroke-width="3"/></svg>'
    for c in [AZUL] * 2 + [NARANJA] * 8)
s3 = lamina(3, "Un número resume el tamaño del cliente, pero deja fuera a 8 de cada 10 en riesgo",
            f"""<div class="fila">
      <div class="col">
        <div class="ct">Lo que gana con un solo número (el tamaño)</div>
        <div class="dato"><b class="azul">50</b><span>de cada 100 partes de la información de 21 columnas en un solo número: ingreso, cupo, gasto y uso de la tarjeta.</span></div>
      </div>
      <div class="col ancha">
        <div class="ct">Lo que pierde: el riesgo va por otro eje</div>
        <img class="graf" src="graficas/g_mapa.png" alt="Mapa de la cartera: tamaño frente a riesgo">
        <p class="texto-m"><b class="naranja">8.214</b> de los 10.046 clientes de peor puntaje no están entre los más «grandes».</p>
      </div>
      <div class="col">
        <div class="ct">Un caso real: cliente CC141411</div>
        <div class="caso">
          <div><span>Tarjeta</span><b>Signature</b></div>
          <div><span>Ingreso</span><b>₹3,97 millones</b></div>
          <div><span>Tamaño</span><b>más grande que 91 de cada 100</b></div>
          <div class="malo"><span>Puntaje</span><b>433</b></div>
        </div>
        <p class="pie">Con un solo número se ve seguro. Con dos números entra primero a la lista.</p>
      </div>
    </div>""", antetitulo="Un número o varios")

# ------------------------------------------------------------------ 4. Qué hay detrás
s4 = lamina(4, "Detrás del gasto hay dos conductas, y el método cambia la lista de cupos",
            f"""<div class="dos-tarjetas tres con-graf">
      <div class="tarjeta"><span class="tt azul">Capacidad de gasto</span><p class="tx">cuánto gasta el cliente <b>cada vez</b>: ticket, cupo, ingreso</p>
        <span class="tt azul t2">Frecuencia</span><p class="tx">cuántas <b>veces</b> usa la tarjeta</p>
        <p class="tx gris">El riesgo no es una conducta de este tipo: el puntaje no va con ninguna de las dos.</p></div>
      <div class="tarjeta ancha-t"><span class="tt">Dos métodos, los mismos nombres</span>
        <img class="graf" src="graficas/g_metodos.png" alt="Comunalidad de cada variable con PCFA y con PF">
        <p class="tx gris">PCFA infla lo común (71 frente a 68 de cada 100) y reproduce peor la cartera: error 0,035 frente a 0,019 de PF.</p></div>
      <div class="tarjeta"><b class="numero naranja">1.584</b><p class="tx">de los 10.000 clientes de mayor capacidad cambian si se usa PCFA en vez de PF.</p>
        <p class="tx gris">Cliente CC108559 (Gold): compra poco pero caro. Con PF entra a la lista; con PCFA, no.</p>
        <p class="tx"><b>Usamos PF.</b></p></div>
    </div>""", antetitulo="Qué hay detrás")

# ------------------------------------------------------------------ 5. La recomendación
s5 = f"""
<section class="slide oscura final">
  <div class="tag">La recomendación</div>
  <h1 class="gigante">El ingreso dice cuánto está en juego,<br>no quién va a pagar</h1>
  <div class="flujo">
    <div class="paso"><b>8.301</b><span><em>1 · Quién entra:</em> los clientes con 560 puntos o menos, en todas las tarjetas. Deben el 21,6 % del saldo de la cartera.</span></div>
    <div class="paso fuerte"><b>85,6 %</b><span><em>2 · En qué orden:</em> los 3.998 grandes (zona A) concentran ese saldo de la lista. Primero, llamada del gestor; los 4.303 pequeños, mensajes.</span></div>
    <div class="paso"><b>0</b><span><em>3 · Cupos sin puntaje:</em> ningún aumento ni ascenso de tarjeta sin pasar el puntaje. El monto, por capacidad calculada con PF.</span></div>
  </div>
  <div class="recom"><b>Además:</b> los 881 clientes de perfil raro que quedan fuera de la lista van a revisión de la cuenta, no a cobranza.</div>
  <div class="pag">5 / {TOTAL}</div>
</section>"""

# ------------------------------------------------------------------ 6. Lo que no sabemos
limites = [
    ("Quién cae en mora", "No hay datos de mora: usamos el puntaje. Falta el historial de pagos de 6 a 12 meses."),
    ("Qué causa el riesgo", "Son asociaciones en una foto de un momento, no causas."),
    ("A quién no se le aplica", "1.641 clientes de perfil raro: revisión a mano."),
]
filas_lim = "".join(f'<div class="lim"><b>{t}</b><span>{d}</span></div>' for t, d in limites)
s6 = lamina(6, "Lo que no sabemos todavía", f"""<div class="fila seis">
      <div class="col"><div class="limites una">{filas_lim}</div></div>
      <div class="col ancha"><div class="ct naranja">Si las cifras valen en su banco: frente a datos reales de India</div>
        <div class="veces"><div><b>4×</b><span>gasta</span></div><div><b>11×</b><span>debe</span></div><div><b>2×</b><span>usa del cupo</span></div></div>
        <img class="graf" src="graficas/g_real.png" alt="Cupo frente a uso del cupo, India real y cartera simulada">
        <p class="pie">En India, donde el cupo es más alto se usa menos de él; en esta cartera no. Se lleva el método, y los conteos se recalculan con su cartera.</p></div>
    </div>""", antetitulo="Los límites")

extra = """
.combo-bajo { height: 360px; }
.combo-bajo .cbbar { background: var(--naranja); }
.combo-bajo .cbr { background: transparent; font-size: 28px; }
.combo-bajo .cbt { color: #C9D4E2; }
.p-chica { width: 46px; height: 100px; }
.gente { gap: 10px; flex-wrap: wrap; max-width: 300px; }
.texto-m { font-size: 26px; line-height: 1.4; margin-top: 26px; }
.caso { background: #fff; border-radius: 20px; padding: 18px 28px; }
.caso > div { display: flex; justify-content: space-between; gap: 16px; padding: 14px 0; border-bottom: 1px solid var(--line); font-size: 22px; }
.caso > div:last-child { border-bottom: 0; }
.caso span { color: var(--muted); }
.caso .malo b { color: var(--naranja); font-size: 44px; }
.dos-tarjetas.tres { grid-template-columns: 1fr 1fr 1fr; gap: 40px; }
.tres .tarjeta { padding: 44px 44px; }
.tres .tx { margin-top: 12px; line-height: 1.4; }
.tres .tx.gris { color: var(--muted); font-size: 22px; margin-top: 28px; }
.tres .t2 { display: block; margin-top: 34px; }
.metodo { display: grid; grid-template-columns: 1fr 120px 120px; align-items: baseline; gap: 10px; margin-top: 26px; }
.metodo span { font-size: 21px; color: #4A5568; }
.metodo b { font-size: 40px; font-weight: 800; text-align: right; }
.metodo.cab { margin-top: 4px; }
.metodo.cab em { font-style: normal; font-weight: 700; font-size: 20px; text-align: right; }
.numero { display: block; font-size: 130px; font-weight: 800; line-height: 1; letter-spacing: -.03em; }
.paso em { font-style: normal; font-weight: 700; color: #fff; display: block; margin-bottom: 6px; }
.final .recom { margin-top: 60px; }
.graf { display: block; width: 100%; height: auto; }
.ancha-t .graf { margin-top: 10px; max-height: 450px; width: auto; max-width: 100%; }
.con-graf .tarjeta { padding: 36px 40px; }
.dos-tarjetas.tres.con-graf { grid-template-columns: 0.8fr 1.25fr 0.8fr; }
.seis { gap: 90px; }
.limites.una { grid-template-columns: 1fr; gap: 40px; }
.veces { display: flex; gap: 56px; margin-bottom: 14px; }
.veces b { font-size: 64px; font-weight: 800; color: var(--naranja); line-height: 1; }
.veces span { display: block; font-size: 20px; color: var(--muted); margin-top: 4px; }
.limites { display: grid; grid-template-columns: 1fr 1fr; gap: 34px 80px; }
.lim { border-top: 4px solid var(--naranja); padding-top: 18px; }
.lim b { display: block; font-size: 30px; margin-bottom: 10px; }
.lim span { display: block; font-size: 23px; line-height: 1.45; color: #4A5568; }
"""

css = (AQUI.parent / "presentacion" / "estilo.css").read_text(encoding="utf-8") + extra
html = f"""<!doctype html><html lang="es"><head><meta charset="utf-8">
<title>Más rico, más seguro</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap" rel="stylesheet">
<style>{css}</style></head><body>
{s1}{s2}{s3}{s4}{s5}{s6}
</body></html>"""
(AQUI / "presentacion_final.html").write_text(html, encoding="utf-8")
print("ok")
