document.addEventListener("DOMContentLoaded", function () {
  const slider = document.getElementById("my-slider");

  const chartContainer = document.getElementById("chart-container");

  function updateChart(sliderValue) {
    const newData = [1, 2, 3, 4, 5].map(x => x * sliderValue);

    fig.data[0].y = newData;

    fig.updateLayout({ title: `Slider value: ${sliderValue}` });

    Plotly.newPlot(chartContainer, fig);
  }

  updateChart(slider.value);

  slider.addEventListener("change", function () {
    updateChart(this.value);
  });
});
