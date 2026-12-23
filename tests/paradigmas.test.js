const { describe, it } = require("node:test");
const assert = require("node:assert/strict");

const { multiplosDeDez } = require("../paradigmas/prolog/lista 1 (David)/Ex3.js");
const { maiorValor } = require("../paradigmas/prolog/lista 1 (David)/Ex4.js");
const { salarioLiquido } = require("../paradigmas/prolog/lista 1 (David)/Ex5.js");

describe("Ex3 – múltiplos de 10", () => {
  it("retorna múltiplos positivos", () => {
    assert.deepEqual(multiplosDeDez([1, 10, 2, 20, 35, 40]), [10, 20, 40]);
  });

  it("retorna array vazio para entrada vazia", () => {
    assert.deepEqual(multiplosDeDez([]), []);
  });

  it("retorna múltiplos negativos corretamente (30 também é múltiplo de 10)", () => {
    assert.deepEqual(multiplosDeDez([-10, -5, 0, 30]), [-10, 0, 30]);
  });

  it("não muta o array original", () => {
    const original = [1, 10, 20];
    multiplosDeDez(original);
    assert.deepEqual(original, [1, 10, 20]);
  });
});

describe("Ex4 – maior valor", () => {
  it("encontra o maior entre positivos", () => {
    assert.equal(maiorValor([1, 10, 2, 20]), 20);
  });

  it("funciona com todos negativos", () => {
    assert.equal(maiorValor([-5, -1, -100]), -1);
  });

  it("lança erro para array vazio", () => {
    assert.throws(() => maiorValor([]), /não pode ser vazio/);
  });

  it("não muta o array original", () => {
    const original = [3, 7, 2];
    maiorValor(original);
    assert.deepEqual(original, [3, 7, 2]);
  });
});

describe("Ex5 – salário líquido", () => {
  it("isento para salário até 900 (abaixo do limite)", () => {
    assert.equal(salarioLiquido(800), 800);
  });

  it("isento exatamente em 900 (limite superior da faixa isenta)", () => {
    assert.equal(salarioLiquido(900), 900);
  });

  it("5% acima de 900 até 1500", () => {
    assert.ok(Math.abs(salarioLiquido(901) - 901 * 0.95) < 1e-9);
  });

  it("5% também se aplica a valores fracionários acima de 900", () => {
    assert.ok(Math.abs(salarioLiquido(900.5) - 900.5 * 0.95) < 1e-9);
  });

  it("5% exatamente em 1500 (limite superior da faixa 5%)", () => {
    assert.ok(Math.abs(salarioLiquido(1500) - 1500 * 0.95) < 1e-9);
  });

  it("10% acima de 1500 até 2500", () => {
    assert.ok(Math.abs(salarioLiquido(1501) - 1501 * 0.90) < 1e-9);
  });

  it("10% também se aplica a valores fracionários acima de 1500", () => {
    assert.ok(Math.abs(salarioLiquido(1500.5) - 1500.5 * 0.90) < 1e-9);
  });

  it("10% exatamente em 2500 (limite superior da faixa 10%)", () => {
    assert.ok(Math.abs(salarioLiquido(2500) - 2500 * 0.90) < 1e-9);
  });

  it("20% acima de 2500 (corrigido de 25% para 20%)", () => {
    assert.ok(Math.abs(salarioLiquido(2600) - 2600 * 0.80) < 1e-9);
  });
});
