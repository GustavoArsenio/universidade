/**
 * Exercício 4: Retorna o maior valor de um array sem mutá-lo.
 */

/**
 * Retorna o maior valor do array informado, sem alterar o array original.
 * @param {number[]} numeros - Array de números inteiros (não vazio).
 * @returns {number} O maior valor encontrado.
 * @throws {Error} Se o array estiver vazio.
 */
function maiorValor(numeros) {
  if (numeros.length === 0) {
    throw new Error("O array não pode ser vazio para calcular o maior valor.");
  }
  return numeros.reduce((maior, atual) => (atual > maior ? atual : maior));
}

// Demo via linha de comando
if (require.main === module) {
  const numeros = [1, 10, 2, 20, 35, 40];
  console.log("Maior valor:", maiorValor(numeros));
}

module.exports = { maiorValor };
