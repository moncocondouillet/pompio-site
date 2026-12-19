(() => {
  const input = document.getElementById("litres");
  const euros = new Intl.NumberFormat("fr-FR", { style: "currency", currency: "EUR" });
  const priceGap = 1859 - 1844; // millièmes d’euro par litre, capture de Yerres
  function update() {
    const litres = input.valueAsNumber;
    input.setAttribute("aria-valuetext", litres + " litres");
    document.getElementById("quantity").textContent = litres + " L";
    document.getElementById("delta").value = euros.format(litres * priceGap / 1000);
    document.getElementById("saving").textContent = "de moins sur " + litres + " L";
  }
  input.addEventListener("input", update);
  update();
  input.closest(".volume").hidden = false;
})();
