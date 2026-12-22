/* The field on the page "Find a function" that filters its tables.
 *
 * The page is complete without this script. A row is shown when the names in it
 * contain every word that was typed; capitals and underscores do not count, so
 * "getmodelfrom" finds getModelFromHomology and get_model_from_homology. When no
 * name matches, the summaries and notes are searched too. ?name=canProduce in
 * the address fills the field.
 */
(function () {
  "use strict";

  function plain(text) {
    return text.toLowerCase().replace(/_/g, "");
  }

  function start() {
    var article = document.querySelector(".bd-article");
    var first = article && article.querySelector("section section");
    if (!first) return;
    var sections = Array.from(article.querySelectorAll("section section")).map(function (section) {
      return {
        element: section,
        rows: Array.from(section.querySelectorAll("tbody tr")).map(function (row) {
          var names = Array.from(row.querySelectorAll("code")).map(function (code) { return code.textContent; });
          return { element: row, names: plain(names.join(" ")), text: plain(row.textContent) };
        })
      };
    });
    var total = sections.reduce(function (sum, section) { return sum + section.rows.length; }, 0);

    var field = document.createElement("div");
    field.className = "function-filter";
    field.innerHTML = '<label for="function-filter">Name of a function, or a part of it</label>' +
      '<input id="function-filter" type="search" autocomplete="off" autocapitalize="off" spellcheck="false">' +
      '<p role="status"></p>';
    first.before(field);
    var input = field.querySelector("input"), status = field.querySelector("p");

    function filter() {
      var typed = input.value.trim(), words = plain(typed).split(/\s+/).filter(Boolean), count = 0;
      function matches(key) {
        return function (row) { return words.every(function (word) { return row[key].indexOf(word) >= 0; }); };
      }
      var named = sections.some(function (section) { return section.rows.some(matches("names")); });
      var match = matches(named ? "names" : "text");
      sections.forEach(function (section) {
        var found = 0;
        section.rows.forEach(function (row) {
          row.element.hidden = !match(row);
          if (!row.element.hidden) found += 1;
        });
        section.element.hidden = !found;
        count += found;
      });
      article.classList.toggle("filtered", words.length > 0);
      var rows = count + (count === 1 ? " row" : " rows");
      if (!words.length) status.textContent = total + " rows";
      else if (!count) status.textContent = "Nothing on this page contains “" + typed + "”.";
      else status.textContent = named ? rows : "No name contains “" + typed + "”. It is in the text of " + rows + ".";
    }

    input.value = new URLSearchParams(location.search).get("name") || "";
    input.addEventListener("input", filter);
    addEventListener("pageshow", filter); /* the browser restores the field after "back" */
    filter();
  }

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", start);
  else start();
})();
