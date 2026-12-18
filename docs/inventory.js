for (const row of document.querySelectorAll("article tbody tr")) {
  for (const link of row.querySelectorAll("a")) {
    const verdict = link.textContent.split(" · ")[1]
    if (["Buy", "Negotiate", "Pass", "Sold"].includes(verdict)) {
      link.dataset.verdict = verdict
    }
  }
}
