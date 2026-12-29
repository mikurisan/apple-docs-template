const figure = document.querySelector('#spread-demo');
const slider = figure.querySelector('input');
const [left, right] = figure.querySelectorAll('circle');
slider.addEventListener('input', () => {
  const d = slider.valueAsNumber;
  figure.querySelector('output').value = d;
  left.setAttribute('cx', 180 - 24 * d);
  right.setAttribute('cx', 180 + 24 * d);
  const deviation = (Math.sqrt(2 / 3) * d).toFixed(2);
  figure.querySelector('figcaption').textContent =
    `Readings: ${14 - d}, 14, ${14 + d} · Mean: 14 · Standard deviation: ${deviation}`;
});
