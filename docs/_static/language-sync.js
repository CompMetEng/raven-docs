/* The language of the examples: MATLAB, Python or both.
 *
 * A page holds the examples of both languages (docs/_ext/site_language.py), and
 * data-language on <html> says which are shown. The button in the header goes
 * from both to MATLAB, to Python and to both again. The choice is stored in
 * localStorage, so it holds on the next pages, in other browser tabs and on
 * later visits. ?lang=matlab, ?lang=python or ?lang=both in the address shows a
 * page in that language and does not change the stored choice.
 *
 * Tab sets with other labels, such as "Python (pip)" and "MATLAB (Add-Ons)",
 * follow the language: the first tab whose label names it is selected.
 */
(function () {
  "use strict";

  var KEY = "docs-language";
  var NEXT = { both: "matlab", matlab: "python", python: "both" };
  var NAME = { both: "MATLAB and Python", matlab: "MATLAB", python: "Python" };
  var root = document.documentElement;
  var article, blocks, note, status, printed;

  function all(selector, parent) {
    return Array.from((parent || document).querySelectorAll(selector));
  }

  function known(value) {
    return Object.prototype.hasOwnProperty.call(NAME, value || "") ? value : null;
  }

  function stored() {
    try {
      return known(localStorage.getItem(KEY));
    } catch (error) {
      return null; /* storage is blocked: the choice holds for the open page */
    }
  }

  function asked() {
    return known((new URLSearchParams(location.search).get("lang") || "").toLowerCase());
  }

  function has(element, language) {
    return language === "both" || element.classList.contains(language);
  }

  function top(element) {
    return element.getBoundingClientRect().top;
  }

  function choice(language) {
    return '<button type="button" data-language="' + language + '">' + NAME[language] + "</button>";
  }

  /* Tabs that are not a pair of examples. */
  function selectTabs(language) {
    if (language === "both") return;
    all(".sd-tab-set", article).forEach(function (set) {
      var labels = Array.from(set.children).filter(function (child) { return child.classList.contains("sd-tab-label"); });
      var names = function (label) { return label.textContent.toLowerCase().indexOf(language) >= 0; };
      var match = labels.filter(names)[0];
      var shown = labels.filter(function (label) { return label.previousElementSibling.checked; })[0];
      if (match && !(shown && names(shown))) match.previousElementSibling.checked = true;
    });
  }

  function show(language) {
    root.dataset.language = language;
    all("button.language-switch").forEach(function (button) {
      var text = "Examples: " + NAME[language] + ". Change to " + NAME[NEXT[language]] + (NEXT[language] === "both" ? "" : " only");
      button.setAttribute("aria-label", text);
      button.title = text;
    });
    blocks.forEach(function (block) {
      var chosen = has(block, language);
      block.open = chosen;
      block.classList.toggle("chosen", chosen);
      block.firstElementChild.tabIndex = chosen ? -1 : 0;
    });
    /* The closed line stands below the shown example. */
    all(".example-pair", article).forEach(function (pair) {
      var last = pair.querySelector(":scope > .language." + (language === "python" ? "matlab" : "python"));
      if (last) pair.append(last);
    });
    selectTabs(language);
    printed.textContent = language === "both" ? "" : "This copy shows the " + NAME[language] + " version of the page.";
  }

  /* The line below the title: the first visit, or a link that asks for a language. */
  function explain() {
    var link = asked(), own = stored(), html = "";
    if (blocks.length && !link && !own) {
      html = "This page shows MATLAB and Python. Show only " + choice("matlab") + " or " + choice("python") + ".";
    } else if (blocks.length && link && link !== own && (own || link !== "both")) {
      html = "The link to this page shows " + NAME[link] + ". " +
        (own ? "Your choice is " + NAME[own] + ". Show " + choice(own) : "Show " + choice(link === "python" ? "matlab" : "python") + " or " + choice("both")) + ".";
    }
    note.innerHTML = html;
    note.hidden = !html;
    var section = link && location.hash.length > 1 && document.getElementById(decodeURIComponent(location.hash.slice(1)));
    var heading = section && section.querySelector("h2, h3");
    if (heading && html) heading.after(note);
  }

  function choose(language) {
    /* What stands at the top of the window keeps its place. */
    var fixed = all("h1, h2, h3, .language", article).filter(function (element) {
      return element.getClientRects().length && (!element.matches(".language") || has(element, language));
    }).sort(function (a, b) { return Math.abs(top(a) - 80) - Math.abs(top(b) - 80); })[0];
    var before = fixed && top(fixed);
    try {
      localStorage.setItem(KEY, language);
    } catch (error) {
      /* storage is blocked */
    }
    var url = new URL(location.href);
    if (url.searchParams.has("lang")) {
      url.searchParams.delete("lang");
      history.replaceState(history.state, "", url);
    }
    show(language);
    note.hidden = true;
    if (fixed) scrollBy({ top: top(fixed) - before, behavior: "instant" });
    status.textContent = "The page shows " + NAME[language] + ".";
  }

  function line(className) {
    var element = document.createElement("p");
    element.className = className;
    return element;
  }

  function start() {
    article = document.querySelector(".bd-article");
    if (!article) return;
    var title = article.querySelector("h1") || article.firstElementChild;
    blocks = all("details.language", article);
    note = line("language-note");
    note.hidden = true;
    printed = line("language-note language-printed");
    status = line("visually-hidden sr-only");
    status.setAttribute("role", "status");
    title.after(note, printed);
    article.append(status);

    all(".example-pair", article).forEach(function (pair) {
      var both = line("language-only");
      both.innerHTML = "Show only " + choice("matlab") + " " + choice("python");
      pair.prepend(both);
    });
    blocks.forEach(function (block) {
      /* A chosen example does not close. */
      block.firstElementChild.addEventListener("click", function (event) {
        if (block.classList.contains("chosen")) event.preventDefault();
      });
      /* The list "On this page" names the language of a section that exists in one. */
      var section = block.closest("section[id]");
      if (!block.classList.contains("only") || !section || section.querySelector(".example-pair")) return;
      all('.page-toc a[href="#' + CSS.escape(section.id) + '"]').forEach(function (link) {
        link.append(" (" + NAME[block.classList.contains("python") ? "python" : "matlab"] + ")");
      });
    });
    var one = document.querySelector(".language-one[data-guide]");
    if (one) {
      var guide = line("language-note"), link = document.createElement("a");
      link.href = one.dataset.guide;
      link.textContent = one.dataset.title;
      guide.append(one.textContent + ". In both languages: ", link, ".");
      title.after(guide);
    }

    var update = function () { show(asked() || stored() || "both"); explain(); };
    update();
    root.classList.add("language-ready");
    addEventListener("storage", function (event) { if (event.key === KEY) update(); });
    addEventListener("pageshow", function (event) { if (event.persisted) update(); });
    document.addEventListener("click", function (event) {
      var target = event.target.closest("button.language-switch, button[data-language], nav.language-switch a");
      if (!target) return;
      if (target.matches("button.language-switch")) {
        choose(NEXT[root.dataset.language]);
      } else if (target.matches("button")) {
        choose(target.dataset.language);
        if (document.activeElement === document.body) document.querySelector("button.language-switch").focus({ preventScroll: true });
      } else if (target.getAttribute("aria-current")) {
        event.preventDefault();
      } else {
        /* An API page: the function in view, on the page of the other language. */
        var functions = JSON.parse(target.parentElement.dataset.functions), here = "";
        all("section[id]", article).forEach(function (section) {
          if (functions[section.id] && top(section) < innerHeight / 2) here = section.id;
        });
        if (here) target.href = functions[here];
      }
    });
  }

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", start);
  else start();
})();
