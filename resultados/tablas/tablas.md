# Resultados de las corridas

Métricas promedio por mes de scoring; IC 95% bootstrap por CUIT (100 réplicas). Orden de las métricas según 2.14: principales (PR-AUC, captura, precisión, lift), secundarias (AUC, Gini) y calibración (Brier, p media / tasa).

| Modelo | Target | Valid. | Montos | Macro | Edad/sexo | Train | Test (meses) | % pos. | PR-AUC [IC 95%] | Captura top 5/10/20% | Precisión top 10% | Lift top 10% | AUC [IC 95%] | Gini | Brier | p media / tasa |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| XGBoost | A (t+2..t+4) | CUIT | principal | no | sí | 26,6M | 6,7M (22) | 6,5% | 0,267 [0,265; 0,269] | 26,4% / 41,3% / 60,4% | 26,9% | 4,13× | 0,800 [0,799; 0,802] | 0,601 | 0,179 | 6,0 |
| XGBoost | A (t+2..t+4) | OOT | principal | no | sí | 19,7M | 847 mil (3) | 5,9% | 0,221 [0,216; 0,225] | 24,8% / 38,6% / 57,3% | 22,6% | 3,86× | 0,783 [0,780; 0,785] | 0,566 | 0,189 | 6,7 |
| XGBoost | B (t+2..t+7) | CUIT | principal | no | sí | 23,2M | 5,8M (19) | 7,6% | 0,308 [0,306; 0,311] | 26,6% / 42,0% / 61,3% | 31,7% | 4,20× | 0,805 [0,803; 0,806] | 0,609 | 0,174 | 5,2 |
| XGBoost | B (t+2..t+7) | CUIT | principal | no | no | 23,2M | 5,8M (19) | 7,6% | 0,297 [0,294; 0,299] | 25,9% / 41,0% / 59,9% | 30,9% | 4,10× | 0,796 [0,794; 0,797] | 0,591 | 0,177 | 5,3 |
| XGBoost | B (t+2..t+7) | CUIT | real | no | sí | 23,2M | 5,8M (19) | 7,6% | 0,307 [0,305; 0,310] | 26,5% / 42,0% / 61,2% | 31,7% | 4,20× | 0,804 [0,802; 0,805] | 0,608 | 0,175 | 5,2 |
| XGBoost | B (t+2..t+7) | CUIT | nominal | no | sí | 23,2M | 5,8M (19) | 7,6% | 0,308 [0,306; 0,311] | 26,6% / 42,1% / 61,3% | 31,8% | 4,21× | 0,805 [0,803; 0,806] | 0,610 | 0,175 | 5,2 |
| XGBoost | B (t+2..t+7) | CUIT | ratios | no | sí | 23,2M | 5,8M (19) | 7,6% | 0,296 [0,294; 0,299] | 25,7% / 40,8% / 60,2% | 30,8% | 4,08× | 0,798 [0,797; 0,800] | 0,597 | 0,178 | 5,3 |
| XGBoost | B (t+2..t+7) | CUIT | principal | sí | sí | 23,2M | 5,8M (19) | 7,6% | 0,315 [0,312; 0,317] | 27,1% / 42,6% / 61,7% | 32,1% | 4,26× | 0,807 [0,806; 0,808] | 0,614 | 0,172 | 5,1 |
| LightGBM | B (t+2..t+7) | CUIT | principal | no | sí | 23,2M | 5,8M (19) | 7,6% | 0,310 [0,307; 0,312] | 26,7% / 42,1% / 61,4% | 31,8% | 4,21× | 0,805 [0,804; 0,806] | 0,610 | 0,174 | 5,1 |
| Logística | B (t+2..t+7) | CUIT | principal | no | sí | 5,8M | 5,8M (19) | 7,6% | 0,261 [0,258; 0,263] | 23,3% / 37,8% / 56,8% | 28,5% | 3,78× | 0,778 [0,776; 0,779] | 0,555 | 0,186 | 5,5 |
| Logística | B (t+2..t+7) | CUIT | principal | sí | sí | 5,8M | 5,8M (19) | 7,6% | 0,261 [0,258; 0,264] | 23,3% / 37,8% / 56,8% | 28,5% | 3,78× | 0,778 [0,776; 0,779] | 0,556 | 0,185 | 5,4 |
| XGBoost | B (t+2..t+7) | OOT | principal | no | sí | 12,3M | 876 mil (3) | 7,3% | 0,271 [0,266; 0,276] | 24,7% / 39,0% / 57,9% | 28,7% | 3,90× | 0,787 [0,785; 0,790] | 0,573 | 0,194 | 5,5 |
| XGBoost | B (t+2..t+7) | OOT | real | no | sí | 12,3M | 876 mil (3) | 7,3% | 0,271 [0,266; 0,276] | 24,8% / 39,1% / 57,9% | 28,7% | 3,91× | 0,787 [0,785; 0,790] | 0,573 | 0,183 | 5,3 |
| XGBoost | B (t+2..t+7) | OOT | nominal | no | sí | 12,3M | 876 mil (3) | 7,3% | 0,270 [0,265; 0,275] | 24,6% / 39,0% / 57,9% | 28,7% | 3,90× | 0,787 [0,785; 0,790] | 0,574 | 0,185 | 5,3 |
| XGBoost | B (t+2..t+7) | OOT | ratios | no | sí | 12,3M | 876 mil (3) | 7,3% | 0,258 [0,254; 0,263] | 23,7% / 37,8% / 56,5% | 27,7% | 3,78× | 0,780 [0,778; 0,783] | 0,560 | 0,189 | 5,4 |
| XGBoost | B (t+2..t+7) | OOT | principal | sí | sí | 12,3M | 876 mil (3) | 7,3% | 0,273 [0,268; 0,278] | 24,8% / 39,2% / 57,9% | 28,8% | 3,92× | 0,787 [0,785; 0,790] | 0,574 | 0,204 | 5,7 |
| XGBoost | C (t+2..t+13) | CUIT | principal | no | sí | 16,6M | 4,1M (13) | 13,3% | 0,539 [0,537; 0,543] | 27,6% / 43,3% / 62,6% | 57,4% | 4,33× | 0,828 [0,827; 0,830] | 0,656 | 0,155 | 2,9 |
| XGBoost | B_t1 (t+1..t+6) | CUIT | principal | no | sí | 24,4M | 6,1M (20) | 6,5% | 0,280 [0,278; 0,282] | 27,5% / 42,8% / 62,0% | 28,0% | 4,28× | 0,806 [0,805; 0,808] | 0,613 | 0,174 | 5,9 |

# Comparaciones en los meses comunes

| Comparación (alternativa vs base) | Meses | Δ captura top 10% (gana) | Δ lift top 10% | Δ PR-AUC (gana) | Δ AUC (gana) |
|---|---|---|---|---|---|
| Modelo: LightGBM vs XGBoost (B, CUIT) | 19 | +0,1 pts (16/19) | +0,01 | +0,001 (17/19) | +0,0005 (19/19) |
| Modelo: Logística vs XGBoost (B, CUIT) | 19 | −4,3 pts (0/19) | −0,43 | −0,048 (0/19) | −0,0271 (0/19) |
| Macro: con vs sin (B, CUIT) | 19 | +0,6 pts (19/19) | +0,06 | +0,006 (19/19) | +0,0025 (19/19) |
| Macro: con vs sin (B, OOT) | 3 | +0,2 pts (3/3) | +0,02 | +0,003 (3/3) | +0,0001 (2/3) |
| Macro en la logística: con vs sin (B, CUIT) | 19 | +0,1 pts (15/19) | +0,01 | 0,000 (15/19) | +0,0002 (17/19) |
| Montos: nominal vs principal (B, CUIT) | 19 | +0,1 pts (11/19) | +0,01 | 0,000 (9/19) | +0,0002 (16/19) |
| Montos: real vs principal (B, CUIT) | 19 | −0,1 pts (7/19) | −0,01 | −0,001 (2/19) | −0,0007 (2/19) |
| Montos: ratios vs principal (B, CUIT) | 19 | −1,2 pts (0/19) | −0,12 | −0,012 (0/19) | −0,0063 (0/19) |
| Montos: nominal vs principal (B, OOT) | 3 | 0,0 pts (1/3) | 0,00 | −0,001 (1/3) | +0,0004 (2/3) |
| Montos: real vs principal (B, OOT) | 3 | 0,0 pts (3/3) | 0,00 | 0,000 (3/3) | −0,0001 (0/3) |
| Montos: ratios vs principal (B, OOT) | 3 | −1,3 pts (0/3) | −0,13 | −0,013 (0/3) | −0,0065 (0/3) |
| Validación: OOT vs CUIT (B) | 3 | −1,3 pts (0/3) | −0,13 | −0,014 (0/3) | −0,0065 (0/3) |
| Validación: OOT vs CUIT (A) | 3 | −0,9 pts (0/3) | −0,09 | −0,007 (0/3) | −0,0049 (0/3) |
| Ventana: t+1 vs t+2 (B, CUIT) | 19 | +0,9 pts (19/19) | +0,09 | −0,026 (0/19) ¹ | +0,0024 (18/19) |
| Sin edad ni sexo vs con (B, CUIT) | 19 | −1,0 pts (0/19) | −0,10 | −0,012 (0/19) | −0,0091 (0/19) |

Diferencias promedio por mes, calculadas solo en los meses de test comunes a las dos corridas; entre paréntesis, en cuántos meses la alternativa supera a la base.  
¹ Distinta tasa de positivos: el PR-AUC no es comparable entre las dos corridas.
