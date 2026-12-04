# Gráficas de la presentación final, hechas con los MISMOS objetos del informe
# (../analisis_synthetic_credit_card.Rmd). Son versiones limpias, para lámina, de:
#   g_tarjeta.png  ← Módulo 18-B, chunk manova_separa_plot (capacidad y puntaje por tarjeta)
#   g_mapa.png     ← Módulos 16-17, mapa C1 × C2 con el 20 % de peor puntaje
#   g_metodos.png  ← Módulo 18, chunk fa_metodos_plot (comunalidad PCFA frente a PF)
#   g_real.png     ← Módulo 20, chunk real_cupo_utilizacion (cupo y utilización, real y sintético)
#
# Uso (desde Entrega/presentacion_final):  Rscript graficas.R
# Si los objetos del informe no están en memoria, se extrae el código del .Rmd y se corre
# completo desde Entrega/ (tarda ~1 minuto; escribe los mismos data/silver y data/gold que
# escribe tejer el informe).

library(ggplot2)

aqui <- normalizePath(".")
if (!exists("m_pf")) {
  owd <- setwd("..")
  codigo <- tempfile(fileext = ".R")
  knitr::purl("analisis_synthetic_credit_card.Rmd", output = codigo, quiet = TRUE)
  pdf(NULL)
  source(codigo, local = globalenv(), echo = FALSE)
  dev.off()
  setwd(owd)
}
dir.create(file.path(aqui, "graficas"), showWarnings = FALSE)

# Paleta de las láminas (validada: azul/naranja, separación CVD ΔE > 20)
AZUL <- "#2E6FA8"; NARANJA <- "#E8833A"; GRIS <- "#C3CAD4"; TINTA <- "#18263A"; SUAVE <- "#6B7585"
AZUL_OSC <- "#5B9BD5"; NARANJA_OSC <- "#E57A2E"; TEXTO_OSC <- "#D4DCE6"; LINEA_OSC <- "#2C4A6B"

tema <- function(oscuro = FALSE, base = 22) {
  txt <- if (oscuro) TEXTO_OSC else TINTA
  sub <- if (oscuro) "#A9B8CB" else SUAVE
  grid <- if (oscuro) LINEA_OSC else "#E2E5EA"
  theme_minimal(base_size = base, base_family = "sans") +
    theme(plot.background = element_rect(fill = "transparent", colour = NA),
          panel.background = element_rect(fill = "transparent", colour = NA),
          panel.grid.minor = element_blank(), panel.grid.major.y = element_blank(),
          panel.grid.major.x = element_line(colour = grid, linewidth = 0.4),
          axis.text = element_text(colour = sub), axis.title = element_text(colour = sub, size = base * 0.8),
          strip.text = element_text(colour = txt, face = "bold", hjust = 0, size = base),
          legend.position = "none", plot.margin = margin(10, 20, 10, 10))
}
guardar <- function(g, nombre, ancho, alto) {
  ggsave(file.path(aqui, "graficas", nombre), g, width = ancho / 100, height = alto / 100,
         dpi = 200, bg = "transparent")
}

# ---------------------------------------------------------------- 1 · Tarjeta: dinero sí, riesgo no
d_t <- rbind(
  data.frame(tarjeta = tarjeta_m, valor = Y_m[, "capacidad"],
             panel = "Capacidad: se separa"),
  data.frame(tarjeta = tarjeta_m, valor = as.numeric(scale(credit$Credit_Score)),
             panel = "Puntaje: no se separa"))
d_t$panel <- factor(d_t$panel, levels = unique(d_t$panel))
g1 <- ggplot(d_t, aes(valor, tarjeta, fill = panel)) +
  geom_boxplot(outlier.shape = NA, width = 0.62, colour = TEXTO_OSC, linewidth = 0.5,
               coef = 1.5) +
  facet_wrap(~panel, ncol = 2) +
  scale_fill_manual(values = c(AZUL_OSC, NARANJA_OSC)) +
  coord_cartesian(xlim = c(-2.6, 2.6)) +
  labs(x = "desviaciones respecto al promedio de la cartera", y = NULL) +
  tema(oscuro = TRUE) + theme(axis.text.y = element_text(colour = TEXTO_OSC, size = 22),
                              panel.spacing = unit(3, "lines"))
guardar(g1, "g_tarjeta.png", 900, 500)

# ---------------------------------------------------------------- 2 · Mapa C1 × C2
set.seed(17)
idx_s <- sample(nrow(scores_pca), 6000)
d_m <- data.frame(C1 = scores_pca[idx_s, "C1"], C2 = scores_pca[idx_s, "C2"], riesgo = en_riesgo[idx_s])
d_m <- d_m[order(d_m$riesgo), ]                       # el naranja encima
c1 <- match(casos[1], credit$Customer_ID)
g2 <- ggplot(d_m, aes(C1, C2)) +
  geom_point(aes(colour = riesgo), size = 1.1, alpha = 0.55, stroke = 0) +
  scale_colour_manual(values = c(`FALSE` = GRIS, `TRUE` = NARANJA)) +
  geom_point(data = data.frame(C1 = scores_pca[c1, "C1"], C2 = scores_pca[c1, "C2"]),
             shape = 21, size = 6, fill = NARANJA, colour = TINTA, stroke = 1.6) +
  annotate("text", x = scores_pca[c1, "C1"], y = scores_pca[c1, "C2"] + 0.55,
           label = "CC141411", colour = TINTA, size = 6, fontface = "bold") +
  annotate("text", x = min(d_m$C1), y = max(d_m$C2), hjust = 0, vjust = 1, size = 6.5,
           colour = NARANJA, fontface = "bold", label = "20 % de peor puntaje") +
  annotate("text", x = min(d_m$C1), y = max(d_m$C2) - 0.6, hjust = 0, vjust = 1, size = 6.5,
           colour = SUAVE, label = "resto de la cartera") +
  labs(x = "C1 · tamaño del cliente  →", y = "C2 · riesgo  →") +
  tema() + theme(panel.grid.major.y = element_line(colour = "#E2E5EA", linewidth = 0.4),
                 axis.text = element_blank())
guardar(g2, "g_mapa.png", 600, 470)

# ---------------------------------------------------------------- 3 · Comunalidad PCFA frente a PF
d_c <- data.frame(var = etiq_corta[rownames(comun)], PCFA = comun$PCFA, PF = comun$PF)
d_c$var[is.na(d_c$var)] <- rownames(comun)[is.na(d_c$var)]
d_c$var <- factor(d_c$var, levels = d_c$var[order(d_c$PF)])
g3 <- ggplot(d_c, aes(y = var)) +
  geom_segment(aes(x = PF, xend = PCFA, yend = var), colour = GRIS, linewidth = 1.6) +
  geom_point(aes(x = PF), colour = AZUL, size = 3.6) +
  geom_point(aes(x = PCFA), colour = NARANJA, size = 3.6) +
  annotate("point", x = c(0.22, 0.62), y = nlevels(d_c$var) + 1.2, colour = c(AZUL, NARANJA), size = 3.6) +
  annotate("text", x = c(0.245, 0.645), y = nlevels(d_c$var) + 1.2, hjust = 0, size = 6, colour = TINTA,
           label = c("PF", "PCFA")) +
  scale_y_discrete(expand = expansion(add = c(0.6, 1.8))) +
  scale_x_continuous(limits = c(0.2, 1), breaks = seq(0.2, 1, 0.2),
                     labels = function(x) paste0(100 * x)) +
  labs(x = "de cada 100 partes de la variable, cuántas son comunes", y = NULL) +
  tema(base = 16) + theme(axis.text.y = element_text(colour = TINTA, size = 15))
guardar(g3, "g_metodos.png", 600, 520)

# ---------------------------------------------------------------- 4 · Real frente a sintético
d_r <- rbind(
  data.frame(cupo = celdas$cupo / 1000, util = celdas$util,
             panel = "India real (RBI, por distrito)"),
  data.frame(cupo = sint_grupos$cupo / 1000, util = sint_grupos$util,
             panel = "Cartera simulada"))
d_r$panel <- factor(d_r$panel, levels = unique(d_r$panel))
rho_lab <- data.frame(panel = levels(d_r$panel),
                      lab = c(sprintf("a más cupo, menos uso\nSpearman %s", sub("\\.", ",", sprintf("%.2f", rho_real))),
                              sprintf("sin relación\nSpearman %s", sub("\\.", ",", sprintf("%.2f", rho_sint_grupos)))))
rho_lab$panel <- factor(rho_lab$panel, levels = levels(d_r$panel))
g4 <- ggplot(d_r, aes(cupo, util, colour = panel)) +
  geom_point(size = 1.4, alpha = 0.5, stroke = 0) +
  geom_text(data = rho_lab, aes(x = Inf, y = 0.97, label = lab), hjust = 1.02, vjust = 1,
            colour = TINTA, size = 4.8, fontface = "bold", lineheight = 0.95) +
  facet_wrap(~panel, ncol = 2, scales = "free_x") +
  scale_colour_manual(values = c(AZUL, NARANJA)) +
  scale_x_log10(labels = function(x) formatC(round(x), format = "d", big.mark = ".")) +
  scale_y_continuous(limits = c(0, 1), labels = function(x) paste0(100 * x, " %")) +
  labs(x = "cupo promedio (₹ miles, escala log)", y = "uso del cupo") +
  tema(base = 15) + theme(panel.grid.major.y = element_line(colour = "#E2E5EA", linewidth = 0.4),
                          strip.text = element_text(size = 15), panel.spacing = unit(2, "lines"))
guardar(g4, "g_real.png", 720, 400)

cat("gráficas en", file.path(aqui, "graficas"), "\n")
