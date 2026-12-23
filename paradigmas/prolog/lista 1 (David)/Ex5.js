/**
 * Exercício 5: Calcula o salário líquido aplicando uma taxa por faixa.
 *
 * Faixas de desconto sobre o salário bruto:
 *   <= 900          → isento (0%)
 *   > 900 até 1500  → 5%
 *   > 1500 até 2500 → 10%
 *   > 2500          → 20%
 */

/**
 * Retorna o salário líquido após desconto de uma única faixa.
 * @param {number} salarioBruto - Salário bruto (valor positivo).
 * @returns {number} Salário líquido já com o desconto aplicável.
 */
function salarioLiquido(salarioBruto) {
  if (salarioBruto <= 900) return salarioBruto;           // isento
  if (salarioBruto <= 1500) return salarioBruto * 0.95;   // 5%
  if (salarioBruto <= 2500) return salarioBruto * 0.90;   // 10%
  return salarioBruto * 0.80;                             // 20%
}

// Demo via linha de comando
if (require.main === module) {
  const salarios = [800, 1400, 2400, 2600];
  for (const s of salarios) {
    console.log(`Bruto: ${s} → Líquido: ${salarioLiquido(s).toFixed(2)}`);
  }
}

module.exports = { salarioLiquido };
