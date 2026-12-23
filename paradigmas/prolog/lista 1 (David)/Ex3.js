/**
 * Exercício 3: Retorna múltiplos de 10 de um array sem mutá-lo.
 */

/**
 * Retorna os múltiplos de 10 do array informado, sem alterar o array original.
 * @param {number[]} numeros - Array de números inteiros.
 * @returns {number[]} Novo contendo apenas os múltiplos de 10.
 */
function multiplosDeDez(numeros) {
  return numeros.filter((n) => n % 10 === 0);
}

// Demo via linha de comando
if (require.main === module) {
  const numeros = [1, 10, 2, 20, 35, 40];
  const resultado = multiplosDeDez(numeros);
  console.log("Múltiplos de 10:", resultado);
}

module.exports = { multiplosDeDez };
